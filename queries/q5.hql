SET hive.cli.print.header=true;
SET hive.resultset.use.unique.column.names=false;

USE nasa_logs;

SELECT
  status,
  cnt AS request_count,
  ROUND(cnt * 100.0 / SUM(cnt) OVER (), 2) AS percent_of_total
FROM (
  SELECT
    status,
    COUNT(*) AS cnt
  FROM nasa_clean
  GROUP BY status
) sub
ORDER BY request_count DESC;
