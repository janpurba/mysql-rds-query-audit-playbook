# MySQL/RDS Query Audit Playbook

An executable, evidence-first workflow for finding expensive MySQL queries, rewriting them safely, and proving whether a deployment actually replaced the old query path.

This repository uses synthetic order data. It contains no employer schemas, service names, repository names, production SQL, or customer information.

## What This Demonstrates

- Ranking query digests by engineering impact, not total runtime alone
- Detecting non-sargable predicates, correlated subqueries, and join multiplication
- Rewriting from a small target set instead of filtering after broad joins
- Designing composite indexes around actual filter, join, and sort order
- Comparing `EXPLAIN ANALYZE` before and after a change
- Verifying business-result equality before accepting a faster query
- Separating historical digest residue from post-deployment execution using `LAST_SEEN`
- Measuring logical and physical read deltas around one exact query

## Lab Scenario

The baseline report intentionally contains common performance smells:

- `DATE(column)` and `UPPER(column)` predicates that block direct index access
- Repeated correlated subqueries for totals and latest status
- `DISTINCT` as a defensive response to a one-to-many join
- Indexes that support individual joins but not the complete access pattern

The optimized version uses:

- A sargable half-open date range
- Target customers and target orders first
- Item pre-aggregation
- Explicit latest-row selection with `ROW_NUMBER()`
- Composite indexes aligned with the target-first plan

## Measured Snapshot

Local Docker run with MySQL 8.4, 50,000 orders, 200,000 order items, 150,000 status-history rows, and seven measured executions per scenario:

| Scenario | Average | P50 | P95 |
|---|---:|---:|---:|
| Baseline before targeted indexes | 209.583 ms | 175.856 ms | 381.539 ms |
| Baseline after targeted indexes | 162.790 ms | 162.360 ms | 178.109 ms |
| Optimized query | 147.559 ms | 146.559 ms | 161.881 ms |

The optimized path reduced P95 by 57.6%, and the validation script confirmed identical output for all 1,000 returned rows. The baseline plan scanned 50,000 orders and executed the dependent latest-status lookup 5,001 times; the optimized plan began with 125 indexed target customers.

The captured [summary](evidence/local-run/SUMMARY.md), [benchmark data](evidence/local-run/benchmark.json), [baseline plan](evidence/local-run/baseline-before-index-explain.txt), [optimized plan](evidence/local-run/optimized-explain.txt), and [digest ranking](evidence/local-run/top-digests.tsv) are committed as reproducible evidence. These are local synthetic measurements, not production capacity claims.

## Quick Start

Requirements: Docker Desktop, Docker Compose, Python 3, and `make`.

```bash
make audit
```

The command generates deterministic data, starts MySQL 8.4 on port `3307`, loads the dataset, captures plans, applies targeted indexes, benchmarks both query shapes, and fails if the business results differ.

Generated evidence is written to `artifacts/`:

- `baseline-before-index-explain.txt`
- `baseline-after-index-explain.txt`
- `optimized-explain.txt`
- `benchmark.json`
- `top-digests.tsv`
- `SUMMARY.md`

Use a smaller dataset when iterating:

```bash
LAB_ORDER_COUNT=10000 make audit
```

Reset the database and volume:

```bash
make reset
```

## Audit Workflow

```mermaid
flowchart LR
    D[Digest ranking] --> O[Query ownership]
    O --> P[EXPLAIN ANALYZE]
    P --> C[Cardinality and index review]
    C --> R[Target-first rewrite]
    R --> V[Result equality validation]
    V --> B[Before and after benchmark]
    B --> X[Digest cutover validation]
```

## Useful Commands

Run static checks:

```bash
make check
```

Capture buffer-pool deltas around one query:

```bash
python3 scripts/buffer_pool_delta.py sql/queries/optimized.sql
```

Inspect current high-impact digests:

```bash
docker compose exec -T mysql mysql --protocol=TCP -h127.0.0.1 -uroot -proot query_audit_lab \
  < sql/audit/top_digests.sql
```

The reusable operational checklist is in [docs/audit-checklist.md](docs/audit-checklist.md).

## RDS Notes

The SQL under `sql/audit/` uses `performance_schema` tables available on MySQL-compatible RDS when Performance Schema is enabled. Permissions and retention depend on the target environment.

Digest tables are cumulative summaries. A digest still appearing after deployment does not prove that the old caller remains active. Compare its `LAST_SEEN` timestamp with the deployment cutoff and show the replacement digest beside it.

## Scope and Safety

This lab demonstrates the audit method on synthetic data. Production changes still require representative parameters, target-engine plans, load testing, rollback SQL, and post-deployment monitoring. Do not run unrestricted diagnostic queries against production without an approved execution window and result-size limits.

## License

[MIT](LICENSE)
