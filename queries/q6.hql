SET hive.cli.print.header=true;
SET hive.resultset.use.unique.column.names=false;

USE nasa_logs;

SELECT
  url,
  COUNT(*) AS count_404
FROM nasa_clean
WHERE status = 404
GROUP BY url
ORDER BY count_404 DESC
LIMIT 10;
