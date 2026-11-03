ADD JAR /opt/hive/lib/hive-contrib-3.1.3.jar;
USE nasa_logs;

SELECT 'Total rows in raw_logs:' AS metric, count(*) AS val FROM raw_logs
UNION ALL
SELECT 'Rows in nasa_clean:' AS metric, count(*) AS val FROM nasa_clean
UNION ALL
SELECT 'Rows failed to parse (NULL host):' AS metric, count(*) AS val FROM raw_logs WHERE host IS NULL;

SELECT * FROM nasa_clean LIMIT 10;

