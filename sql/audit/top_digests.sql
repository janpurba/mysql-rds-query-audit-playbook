SELECT schema_name,
       digest,
       LEFT(digest_text, 180) AS digest_text,
       count_star AS executions,
       ROUND(sum_timer_wait / 1000000000000, 3) AS total_seconds,
       ROUND(avg_timer_wait / 1000000000, 3) AS avg_milliseconds,
       ROUND(sum_rows_examined / NULLIF(count_star, 0), 1) AS rows_examined_per_execution,
       first_seen,
       last_seen
FROM performance_schema.events_statements_summary_by_digest
WHERE schema_name = 'query_audit_lab'
ORDER BY sum_timer_wait DESC
LIMIT 15;
