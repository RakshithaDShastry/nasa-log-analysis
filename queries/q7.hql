SET hive.cli.print.header=true;
SET hive.resultset.use.unique.column.names=false;

USE nasa_logs;

SELECT
  to_date(log_ts) AS req_date,
  SUM(CAST(bytes AS BIGINT)) AS total_bytes
FROM nasa_clean
GROUP BY to_date(log_ts)
ORDER BY req_date;
