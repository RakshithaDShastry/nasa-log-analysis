# Web Server Log Analysis using Hadoop (Flume + Hive + HDFS)

An automated Big Data pipeline to ingest, store, clean, and analyze web server access logs.

**Live API:** https://nasa-log-analysis.onrender.com/docs

---

## Dataset

- **Source**: NASA Kennedy Space Center HTTP server logs for July and August 1995, downloaded from https://ita.ee.lbl.gov/traces/.
- **Size**: About 373 MB uncompressed.
- **Line Count**: 3,461,613 raw lines.
- **Storage Note**: The raw data files are not stored in this repository.

---

## Architecture

The data flows through the following pipeline:

```
Logs -> Flume (spooling directory source) -> HDFS -> Hive (external table, then ORC table) -> Results -> Charts
```

1. **Logs**: Raw web server logs placed into a local directory.
2. **Flume**: Spooling directory source reads new files and streams events to HDFS.
3. **HDFS**: Stores raw text in 128 MB distributed blocks.
4. **Hive**: Parses raw logs with RegexSerDe into an external table, then transforms and stores clean records in an optimized ORC table.
5. **Results**: HiveQL queries output metrics to CSV files.
6. **Charts**: Python scripts generate visual plots from the results.

---

## Tools

- **Operating System**: Ubuntu 22.04 on WSL2
- **Java**: OpenJDK 8
- **Storage and Compute**: Apache Hadoop 3.3.6 (single node, HDFS and YARN)
- **Data Ingestion**: Apache Flume 1.11.0
- **Data Warehouse**: Apache Hive 3.1.3 (Derby embedded metastore)
- **Scripting and Visualization**: Python with pandas and matplotlib

---

## Repo contents

- `nasa_agent.conf`: Flume agent configuration file (spooling directory source, file channel, HDFS sink).
- `create_tables.hql`: HiveQL script to create database, external table `raw_logs`, and ORC table `nasa_clean`.
- `queries/`: Directory containing 8 HiveQL analytical query scripts (`q1.hql` to `q8.hql`).
- `results/`: Directory containing CSV query outputs with headers (`q1.csv` to `q8.csv`).
- `charts/`: Directory containing generated PNG charts (`c1` to `c8`) and the architecture diagram.
- `start_all.sh`: Shell script to start SSH, HDFS daemons, YARN daemons, and run `jps`.
- `stop_all.sh`: Shell script to stop YARN daemons, HDFS daemons, and check remaining processes.

---

## Queries

The project executes 8 analytical queries:

1. **Requests per day**: Counts daily request volume (`to_date(log_ts)`).
2. **Requests per hour**: Aggregates requests across 24 hours of the day (`hour(log_ts)`).
3. **Top 10 hosts**: Finds the most active client host domains and IP addresses.
4. **Top 10 URLs**: Finds the most frequently requested resource paths.
5. **Status codes**: Measures distribution and percentage share of HTTP status codes.
6. **Top 10 URLs with 404**: Pinpoints the most common broken or missing resource links.
7. **Bytes per day**: Computes daily network data transfer in bytes.
8. **Error rate per day**: Calculates the daily percentage of 4xx and 5xx client and server errors.

---

## Results

- **Clean records**: 3,461,612 rows were loaded into the clean table. Exactly 1 cut-off line was dropped from the raw data.
- **Status code breakdown**:
  - `200 OK`: 89.57% (3,100,522 requests)
  - `304 Not Modified`: 7.71% (266,773 requests)
  - `404 Not Found`: 0.60% (20,901 requests)
- **Peak traffic day**: The busiest day was 13 July 1995 with 134,203 requests. This coincides with the STS-70 Space Shuttle launch.
- **Hourly traffic**: The lowest traffic occurs at 04:00 (58,990 requests). The highest traffic occurs at 15:00 (230,665 requests), measured in local server time.
- **Data gaps**: There is no data on 29, 30, 31 July and 2 August 1995.
- **Client hosts**: Top hosts are mostly commercial ISP proxies (Prodigy, AOL). One host represents many users.
- **Resource requests**: Top URLs are logo images and icons. Query 4 counts individual file requests, not complete page visits.

## Charts

![Requests per day](charts/c1_requests_per_day.png)
Busiest day: 13 July 1995 (134,203 requests). The shaded days have no data.

![Requests per hour](charts/c2_requests_per_hour.png)
Quietest at 04:00, busiest at 15:00 (server time).

![Status codes](charts/c5_status_codes.png)
89.57% of requests returned HTTP 200.

![Top 404 URLs](charts/c6_top_404_urls.png)
Missing files that were requested most often.

---

## Problems solved

1. **Flume charset crash**:
   - The 1995 logs contained non-UTF-8 bytes (ISO-8859-1).
   - This caused Flume to crash with `java.nio.charset.MalformedInputException`.
   - Fixed by adding `agent.sources.r1.inputCharset = ISO-8859-1` to `nasa_agent.conf`.

2. **Timezone offset shift**:
   - Timestamps had a `-0400` timezone offset.
   - Parsing with `unix_timestamp(req_time, 'dd/MMM/yyyy:HH:mm:ss Z')` shifted timestamps forward by 4 hours to UTC.
   - Fixed by using `substr(req_time, 1, 20)` to keep the authentic local server time.

3. **Missing terminal newline**:
   - The July file lacked a newline at the very end.
   - The `wc -l` command counts newline characters, so it showed 1 less than the real count.
   - The correct line count was verified using `grep -c ''`.

4. **Malformed requests**:
   - Exactly 13 rows contained malformed HTTP requests with no URL.
   - These rows produced a NULL url in Hive.
   - They were kept in the clean table for accurate total counts, but excluded from URL-specific queries.

---

## How to run

1. Install the required tools: Java 8, Hadoop 3.3.6, Flume 1.11.0, Hive 3.1.3, and Python with pandas and matplotlib.
2. Start Hadoop services:
   ```bash
   ./start_all.sh
   ```
3. Download the raw logs into `~/project/data/raw`:
   - `NASA_access_log_Jul95.gz`
   - `NASA_access_log_Aug95.gz`
   Unzip both files.
4. Copy log files to the spooling directory:
   - First copy each file to a temporary name outside `spool`.
   - Then move (`mv`) each file into `~/project/data/spool` so Flume never reads partially copied files.
5. Run the Flume agent:
   ```bash
   flume-ng agent -n agent -c /opt/flume/conf -f ~/project/nasa_agent.conf
   ```
6. Monitor ingestion. Stop the Flume agent when both files in `spool` are renamed to `.COMPLETED`.
7. Create Hive tables and load data:
   ```bash
   cd ~/hive_meta && hive -f ~/project/create_tables.hql
   ```
   *Note: Always run Hive commands from `~/hive_meta` because the Derby metastore lives there.*
8. Run any analytical query:
   ```bash
   cd ~/hive_meta && hive -f ~/project/queries/qN.hql
   ```
   Replace `qN.hql` with any query file (`q1.hql` to `q8.hql`).

---

## Limitations

- **Dataset size**: The dataset is small (373 MB). It demonstrates the pipeline architecture, not a large-scale cluster test.
- **Proxy aggregation**: Top client hosts are ISP proxies that hide individual user identities.
- **Missing dates**: There are 4 days with no data and 3 partial days. The cause is unknown.

---

## Future scope

- **Real-time ingestion**: Stream logs using Apache Kafka or Apache Spark Streaming instead of batch directory spooling.
- **Session analysis**: Reconstruct user browsing sessions to measure session duration and navigation paths.
- **Anomaly detection**: Build automated models to detect suspicious crawlers and denial-of-service patterns.

