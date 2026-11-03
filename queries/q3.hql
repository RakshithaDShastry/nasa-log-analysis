SET hive.cli.print.header=true;
SET hive.resultset.use.unique.column.names=false;

USE nasa_logs;

SELECT
  host,
  COUNT(*) AS request_count
FROM nasa_clean
GROUP BY host
ORDER BY request_count DESC
LIMIT 10;
