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

SELECT * FROM raw_logs LIMIT 5;
