SET hive.cli.print.header=true;
SET hive.resultset.use.unique.column.names=false;

USE nasa_logs;

SELECT
  to_date(log_ts) AS req_date,
  COUNT(*) AS total_requests,
  SUM(CASE WHEN status >= 400 AND status < 600 THEN 1 ELSE 0 END) AS error_requests,
  ROUND(SUM(CASE WHEN status >= 400 AND status < 600 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS error_rate_percent
FROM nasa_clean
GROUP BY to_date(log_ts)
ORDER BY req_date;
