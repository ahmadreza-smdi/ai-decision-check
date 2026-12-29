-- Ahmadreza Samadi · SQLite 3.25+ · https://a-samadi.com/tools/ai-tool-error-rate/
-- Exact counts only. Replace the first two VALUES lists with your totals.
-- One row per distinct number of calls. Exclude runs with no eligible calls.
-- One error reply at most per call. Inspect status before using the results.
WITH
buckets(calls_per_run, runs) AS (
  VALUES (1,885), (2,401), (3,230), (4,76), (5,14), (6,1)
),
report(errors) AS (VALUES (280)),
totals AS (
  SELECT sum(calls_per_run*runs) AS calls, sum(runs) AS active,
         count(*) AS rows_in, count(DISTINCT calls_per_run) AS sizes,
         min(typeof(calls_per_run) = 'integer' AND calls_per_run BETWEEN 1 AND 1000000
             AND typeof(runs) = 'integer' AND runs BETWEEN 1 AND 1000000) AS valid
  FROM buckets
),
checked AS (
  SELECT calls, active, (SELECT errors FROM report) AS flags,
         CASE WHEN rows_in = 0 OR sizes <> rows_in OR valid IS NOT 1 THEN 'invalid histogram'
              WHEN (SELECT count(*) FROM report) <> 1
                OR typeof((SELECT errors FROM report)) <> 'integer'
                OR (SELECT errors FROM report) NOT BETWEEN 0 AND calls THEN 'invalid error count'
              ELSE 'ok' END AS status
  FROM totals
),
ordered AS (
  SELECT calls_per_run, runs,
         coalesce(sum(calls_per_run*runs) OVER (
           ORDER BY calls_per_run DESC ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
         ),0) AS prior_capacity
  FROM buckets
  WHERE (SELECT status FROM checked) = 'ok'
)
SELECT status,
       CASE WHEN status = 'ok' THEN calls END AS calls,
       CASE WHEN status = 'ok' THEN active END AS runs_with_calls,
       CASE WHEN status = 'ok' THEN flags END AS error_replies,
       CASE WHEN status = 'ok' THEN
         (SELECT sum(min(runs, (max(0, flags-prior_capacity) + calls_per_run-1) / calls_per_run))
          FROM ordered)
       END AS min_runs,
       CASE WHEN status = 'ok' THEN min(active, flags) END AS max_runs
FROM checked;
