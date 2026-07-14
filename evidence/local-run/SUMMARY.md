# Audit Run Summary

| Scenario | Average | P50 | P95 |
|---|---:|---:|---:|
| Baseline before targeted indexes | 209.583 ms | 175.856 ms | 381.539 ms |
| Baseline after targeted indexes | 162.79 ms | 162.36 ms | 178.109 ms |
| Optimized query | 147.559 ms | 146.559 ms | 161.881 ms |

- Business results equal: `true`
- Returned rows: `1000`
- Baseline-to-optimized P95 reduction: `57.6%`
- Dataset and latency are local synthetic evidence, not production capacity claims.
