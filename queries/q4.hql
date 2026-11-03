SET hive.cli.print.header=true;
SET hive.resultset.use.unique.column.names=false;

USE nasa_logs;

SELECT
  url,
  COUNT(*) AS request_count
FROM nasa_clean
GROUP BY url
ORDER BY request_count DESC
LIMIT 10;
