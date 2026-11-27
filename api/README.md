# NASA Web Server Log API

**Live API:** https://nasa-log-analysis.onrender.com/docs (free tier: the first request can take about a minute to wake up)

A small FastAPI service that answers questions about 3.46 million NASA web server log rows (July and August 1995).

**What it is:** a read-only REST API over a Parquet export of the cleaned Hive table `nasa_clean`.
**What it is not:** it does not run Hadoop or Hive. Hadoop (Flume, HDFS, Hive) built and cleaned the data. This API reads the exported file with DuckDB.

Pipeline: Logs -> Flume -> HDFS -> Hive (external table, then ORC) -> Parquet export -> DuckDB -> FastAPI.

## Endpoints
| Endpoint | What it returns |
|---|---|
| `GET /summary` | Row count, date range, days with data, total bytes, % HTTP 200 |
| `GET /requests/daily?start=&end=` | Requests per day (optional date range) |
| `GET /requests/hourly` | Requests per hour of day, server local time (UTC-4) |
| `GET /top/hosts?limit=` | Busiest hosts (many are shared proxies) |
| `GET /top/urls?status=&limit=` | Most requested URLs, optional status filter such as 404 |
| `GET /status-codes` | Status code counts and percent of total |
| `GET /errors/daily` | Daily 4xx and 5xx error rate |
| `GET /missing-days` | Days with no data (29, 30, 31 July and 2 August 1995) |
| `GET /docs` | Interactive API docs |

## Run locally
```
cd api
python -m venv venv && source venv/bin/activate
pip install -r requirements-dev.txt
uvicorn main:app --reload
# open http://127.0.0.1:8000/docs
pytest
```

## Data checks
The tests compare API output with numbers already verified in the Hive queries: 3,461,612 rows, 3,100,522 HTTP 200 requests, 58,990 requests at 04:00, 230,665 at 15:00, 134,203 on 13 July.

## Notes
- Times are the NASA server's local time. Two timezone bugs were found and fixed while building the data (Hive UTC shift, then a Parquet export shift).
- 1 cut-off log line was dropped and 13 rows have no URL, so `/top/urls` ignores them.
- The data is small (373 MB). This shows the pipeline and the API, not large-scale performance.
- Data source: https://ita.ee.lbl.gov/traces/
