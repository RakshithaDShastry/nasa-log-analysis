USE nasa_logs;

SELECT log_ts, host, url, status, bytes
FROM nasa_clean
ORDER BY log_ts ASC
LIMIT 2;

SELECT
  MIN(log_ts) AS min_log_ts,
  MAX(log_ts) AS max_log_ts,
  SUM(CASE WHEN log_ts IS NULL THEN 1 ELSE 0 END) AS null_log_ts_count,
  SUM(CASE WHEN url IS NULL THEN 1 ELSE 0 END) AS null_url_count,
  SUM(CASE WHEN status IS NULL THEN 1 ELSE 0 END) AS null_status_count
FROM nasa_clean;

