#!/usr/bin/env python3

import argparse
import json
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
MYSQL = [
    "docker", "compose", "exec", "-T", "mysql", "mysql",
    "--protocol=TCP", "-h127.0.0.1", "--batch", "--raw", "--skip-column-names",
    "-uroot", "-proot", "query_audit_lab",
]
COUNTERS = (
    "Innodb_buffer_pool_read_requests",
    "Innodb_buffer_pool_reads",
    "Innodb_data_reads",
    "Innodb_data_read",
)


def mysql(sql):
    result = subprocess.run(
        MYSQL, cwd=ROOT, input=sql, text=True, capture_output=True, check=True)
    return result.stdout


def snapshot():
    names = ",".join(f"'{name}'" for name in COUNTERS)
    output = mysql(
        "SELECT VARIABLE_NAME, VARIABLE_VALUE "
        "FROM performance_schema.global_status "
        f"WHERE VARIABLE_NAME IN ({names});")
    values = {}
    for line in output.splitlines():
        name, value = line.split("\t", 1)
        values[name] = int(value)
    return values


def main():
    parser = argparse.ArgumentParser(description="Capture isolated InnoDB buffer-pool counter deltas")
    parser.add_argument("query", type=Path, help="SQL file to execute once")
    args = parser.parse_args()

    before = snapshot()
    mysql(args.query.read_text(encoding="utf-8"))
    after = snapshot()
    delta = {name: after.get(name, 0) - before.get(name, 0) for name in COUNTERS}
    print(json.dumps({"before": before, "after": after, "delta": delta}, indent=2))


if __name__ == "__main__":
    main()
