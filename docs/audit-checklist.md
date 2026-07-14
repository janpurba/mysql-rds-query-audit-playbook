# MySQL/RDS Query Audit Checklist

## 1. Define the Measurement Boundary

- Capture the environment, time window, schema, and deployment cutoff.
- Preserve the exact digest as the stable query identifier.
- Record executions, average latency, rows examined per execution, and total time.
- Separate cumulative counters from deltas collected around the exact test.

## 2. Confirm Query Ownership

- Identify the application endpoint, job, report, or metadata entry that emits the query.
- Confirm parameter distribution with representative values.
- Check whether duplicate rows originate from one-to-many joins before adding `DISTINCT`.

## 3. Inspect the Plan

- Run `EXPLAIN ANALYZE` with representative parameters.
- Compare estimated rows with actual rows to detect stale cardinality.
- Look for non-sargable predicates, repeated subqueries, temporary tables, and excessive loops.
- Check existing indexes before proposing new ones.

## 4. Rewrite Before Forcing

- Start from the smallest target relation and join outward.
- Replace filter-only joins with `EXISTS` where appropriate.
- Pre-aggregate one-to-many sources before joining.
- Select the latest history row explicitly instead of masking multiplication with `DISTINCT`.
- Avoid `FORCE INDEX` unless measured evidence proves it is better than optimizer choice.

## 5. Validate Before/After

- Assert that business results are identical.
- Compare plans, latency percentiles, rows examined, and logical/physical read deltas.
- Run `ANALYZE TABLE` when cardinality estimates are stale.
- Document rollback SQL and post-deployment monitoring.

## 6. Validate the Cutover

- Show old and replacement digests together.
- Compare `LAST_SEEN` with the deployment cutoff.
- Treat an old digest with a stale `LAST_SEEN` as historical residue, not a live caller.
- Do not use digest presence alone as evidence that the legacy query is still active.
