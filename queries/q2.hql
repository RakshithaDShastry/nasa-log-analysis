SET hive.cli.print.header=true;
SET hive.resultset.use.unique.column.names=false;

USE nasa_logs;

SELECT
  hour(log_ts) AS req_hour,
  COUNT(*) AS request_count
FROM nasa_clean
GROUP BY hour(log_ts)
ORDER BY req_hour;
