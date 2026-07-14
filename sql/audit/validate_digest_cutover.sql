-- Replace these values with the exact old/new digest and deployment timestamp.
SET @old_digest = 'OLD_DIGEST_HERE';
SET @new_digest = 'NEW_DIGEST_HERE';
SET @deployment_cutoff = '2026-01-01 00:00:00';

SELECT digest,
       LEFT(digest_text, 180) AS digest_text,
       count_star AS executions,
       first_seen,
       last_seen,
       CASE
           WHEN last_seen >= @deployment_cutoff THEN 'ACTIVE_AFTER_DEPLOYMENT'
           ELSE 'HISTORICAL_ONLY'
       END AS runtime_status
FROM performance_schema.events_statements_summary_by_digest
WHERE digest IN (@old_digest, @new_digest)
ORDER BY FIELD(digest, @old_digest, @new_digest);
