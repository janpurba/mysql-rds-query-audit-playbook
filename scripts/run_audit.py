#!/usr/bin/env python3

import json
import statistics
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
ARTIFACTS = ROOT / "artifacts"
MYSQL = [
    "docker", "compose", "exec", "-T", "mysql", "mysql",
    "--protocol=TCP", "-h127.0.0.1", "--batch", "--raw", "--skip-column-names",
    "-uroot", "-proot", "query_audit_lab",
]


def read_sql(relative_path):
    return (ROOT / relative_path).read_text(encoding="utf-8").strip()


def mysql(sql, check=True):
    result = subprocess.run(
        MYSQL,
        cwd=ROOT,
        input=sql,
        text=True,
        capture_output=True,
        check=False,
    )
    if check and result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip())
    return result.stdout


def timed_runs(sql, iterations=7):
    mysql(sql)
    durations = []
    for _ in range(iterations):
        started = time.perf_counter()
        mysql(sql)
        durations.append((time.perf_counter() - started) * 1000)
    ordered = sorted(durations)
    return {
        "iterations": iterations,
        "average_ms": round(statistics.mean(durations), 3),
        "p50_ms": round(statistics.median(durations), 3),
        "p95_ms": round(ordered[round((len(ordered) - 1) * 0.95)], 3),
        "minimum_ms": round(min(durations), 3),
        "maximum_ms": round(max(durations), 3),
    }


def explain(sql, filename):
    output = mysql("EXPLAIN ANALYZE\n" + sql)
    (ARTIFACTS / filename).write_text(output, encoding="utf-8")


def apply_file(relative_path):
    sql = read_sql(relative_path)
    result = subprocess.run(
        MYSQL[:-1],
        cwd=ROOT,
        input=sql,
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip())


def main():
    ARTIFACTS.mkdir(exist_ok=True)
    baseline = read_sql("sql/queries/baseline.sql")
    optimized = read_sql("sql/queries/optimized.sql")

    mysql("TRUNCATE TABLE performance_schema.events_statements_summary_by_digest;")
    explain(baseline, "baseline-before-index-explain.txt")
    report = {"baseline_before_index": timed_runs(baseline)}

    apply_file("sql/migrations/001_add_targeted_indexes.sql")
    explain(baseline, "baseline-after-index-explain.txt")
    report["baseline_after_index"] = timed_runs(baseline)

    explain(optimized, "optimized-explain.txt")
    report["optimized"] = timed_runs(optimized)

    baseline_rows = mysql(baseline)
    optimized_rows = mysql(optimized)
    if baseline_rows != optimized_rows:
        (ARTIFACTS / "baseline-result.tsv").write_text(baseline_rows, encoding="utf-8")
        (ARTIFACTS / "optimized-result.tsv").write_text(optimized_rows, encoding="utf-8")
        raise RuntimeError("Business result mismatch: baseline and optimized output differ")

    report["validation"] = {
        "business_results_equal": True,
        "result_rows": len([line for line in baseline_rows.splitlines() if line]),
        "captured_at": datetime.now(timezone.utc).isoformat(),
    }

    digest_sql = read_sql("sql/audit/top_digests.sql")
    digest_output = mysql(digest_sql)
    (ARTIFACTS / "top-digests.tsv").write_text(digest_output, encoding="utf-8")
    (ARTIFACTS / "benchmark.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")

    before = report["baseline_before_index"]["p95_ms"]
    after = report["optimized"]["p95_ms"]
    improvement = round((before - after) / before * 100, 1) if before else 0
    summary = f"""# Audit Run Summary

| Scenario | Average | P50 | P95 |
|---|---:|---:|---:|
| Baseline before targeted indexes | {report['baseline_before_index']['average_ms']} ms | {report['baseline_before_index']['p50_ms']} ms | {before} ms |
| Baseline after targeted indexes | {report['baseline_after_index']['average_ms']} ms | {report['baseline_after_index']['p50_ms']} ms | {report['baseline_after_index']['p95_ms']} ms |
| Optimized query | {report['optimized']['average_ms']} ms | {report['optimized']['p50_ms']} ms | {after} ms |

- Business results equal: `true`
- Returned rows: `{report['validation']['result_rows']}`
- Baseline-to-optimized P95 reduction: `{improvement}%`
- Dataset and latency are local synthetic evidence, not production capacity claims.
"""
    (ARTIFACTS / "SUMMARY.md").write_text(summary, encoding="utf-8")
    print(summary)


if __name__ == "__main__":
    main()
