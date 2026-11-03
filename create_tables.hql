-- Run from ~/hive_meta (Derby metastore lives there).

ADD JAR /opt/hive/lib/hive-contrib-3.1.3.jar;

CREATE DATABASE IF NOT EXISTS nasa_logs;

USE nasa_logs;

DROP TABLE IF EXISTS raw_logs;

CREATE EXTERNAL TABLE raw_logs (
  host STRING,
  ident STRING,
  authuser STRING,
  req_time STRING,
  request STRING,
  status STRING,
  bytes STRING
)
ROW FORMAT SERDE 'org.apache.hadoop.hive.contrib.serde2.RegexSerDe'
WITH SERDEPROPERTIES (
  'input.regex' = '([^ ]*) ([^ ]*) ([^ ]*) \\[([^\\]]*)\\] "(.*)" ([0-9]{3}|-) ([0-9]+|-)'
)
LOCATION 'hdfs://localhost:9000/user/rakshitha/nasa_logs/';

DROP TABLE IF EXISTS nasa_clean;

CREATE TABLE nasa_clean (
  host STRING,
  log_ts TIMESTAMP,
  http_method STRING,
  url STRING,
  protocol STRING,
  status INT,
  bytes INT
)
STORED AS ORC;

SET hive.execution.engine=mr;
SET mapreduce.map.memory.mb=2048;
SET mapreduce.reduce.memory.mb=2048;

INSERT OVERWRITE TABLE nasa_clean
SELECT
  host,
  CAST(from_unixtime(unix_timestamp(substr(req_time, 1, 20), 'dd/MMM/yyyy:HH:mm:ss')) AS TIMESTAMP) AS log_ts,
  split(request, ' ')[0] AS http_method,
  split(request, ' ')[1] AS url,
  split(request, ' ')[2] AS protocol,
  CAST(status AS INT) AS status,
  CASE WHEN bytes = '-' OR bytes IS NULL THEN 0 ELSE CAST(bytes AS INT) END AS bytes
FROM raw_logs
WHERE host IS NOT NULL;

