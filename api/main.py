"""NASA web server log API: FastAPI + DuckDB over the cleaned Hive table (exported to Parquet)."""
from datetime import date
from pathlib import Path
from typing import Optional

import duckdb
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

DATA = Path(__file__).parent / "clean" / "nasa_clean.parquet"
if not DATA.exists():
    raise RuntimeError(f"Data file not found: {DATA}")

# One in-memory DuckDB database. Each request uses its own cursor (thread-safe).
con = duckdb.connect()
con.execute("SET memory_limit='300MB'")
con.execute("SET threads=2")
con.execute(f"CREATE VIEW logs AS SELECT * FROM read_parquet('{DATA.as_posix()}')")

app = FastAPI(
    title="NASA Web Server Log API",
    description=(
        "Query results over 3.46M NASA web server log rows (Jul-Aug 1995). "
        "The data was ingested with Flume, stored in HDFS and cleaned with Hive, "
        "then exported to Parquet. This API reads that file with DuckDB. It does not run Hive."
    ),
    version="1.0.0",
)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET"])


def run(sql: str, params: Optional[list] = None) -> list[dict]:
    """Run a parameterised query and return a list of plain dicts (via pandas)."""
    df = con.cursor().execute(sql, params or []).df()
    return df.to_dict("records")


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse("/docs")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/summary")
def summary():
    """Headline numbers for the whole dataset."""
    row = run("""
        SELECT COUNT(*) AS rows,
               CAST(MIN(log_ts) AS VARCHAR) AS first_request,
               CAST(MAX(log_ts) AS VARCHAR) AS last_request,
               COUNT(DISTINCT CAST(log_ts AS DATE)) AS days_with_data,
               CAST(SUM(bytes) AS BIGINT) AS total_bytes,
               ROUND(100.0 * SUM(CASE WHEN status = 200 THEN 1 ELSE 0 END) / COUNT(*), 2) AS pct_status_200
        FROM logs""")[0]
    row["note"] = "Times are the NASA server's local time (UTC-4)."
    return row


@app.get("/requests/daily")
def requests_daily(start: Optional[date] = None, end: Optional[date] = None):
    """Requests per day. Days with no data are not listed (see /missing-days)."""
    if start and end and start > end:
        raise HTTPException(400, "start must be on or before end")
    where, params = [], []
    if start:
        where.append("CAST(log_ts AS DATE) >= ?")
        params.append(start)
    if end:
        where.append("CAST(log_ts AS DATE) <= ?")
        params.append(end)
    clause = ("WHERE " + " AND ".join(where)) if where else ""
    return run(f"""
        SELECT CAST(CAST(log_ts AS DATE) AS VARCHAR) AS day, COUNT(*) AS requests
        FROM logs {clause} GROUP BY 1 ORDER BY 1""", params)


@app.get("/requests/hourly")
def requests_hourly():
    """Requests per hour of day (0-23), server local time."""
    return run("SELECT hour(log_ts) AS hour, COUNT(*) AS requests FROM logs GROUP BY 1 ORDER BY 1")


@app.get("/top/hosts")
def top_hosts(limit: int = Query(10, ge=1, le=100)):
    """Busiest client hosts. Many are proxies shared by many users."""
    return run("SELECT host, COUNT(*) AS requests FROM logs GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT ?", [limit])


@app.get("/top/urls")
def top_urls(
    status: Optional[int] = Query(None, ge=100, le=599, description="Only count this HTTP status, e.g. 404"),
    limit: int = Query(10, ge=1, le=100),
):
    """Most requested URLs. Counts files, not page visits (images inflate counts)."""
    where, params = ["url IS NOT NULL"], []
    if status is not None:
        where.append("status = ?")
        params.append(status)
    params.append(limit)
    return run(f"""
        SELECT url, COUNT(*) AS requests FROM logs
        WHERE {' AND '.join(where)} GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT ?""", params)


@app.get("/status-codes")
def status_codes():
    """HTTP status code distribution with percent of total."""
    return run("""
        SELECT status, COUNT(*) AS requests,
               ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS percent
        FROM logs GROUP BY 1 ORDER BY 2 DESC""")


@app.get("/errors/daily")
def errors_daily():
    """Daily error rate: 4xx and 5xx requests divided by all requests."""
    return run("""
        SELECT CAST(CAST(log_ts AS DATE) AS VARCHAR) AS day,
               COUNT(*) AS requests,
               CAST(SUM(CASE WHEN status >= 400 THEN 1 ELSE 0 END) AS BIGINT) AS error_requests,
               ROUND(100.0 * SUM(CASE WHEN status >= 400 THEN 1 ELSE 0 END) / COUNT(*), 2) AS error_rate_percent
        FROM logs GROUP BY 1 ORDER BY 1""")


@app.get("/missing-days")
def missing_days():
    """Calendar days between the first and last request that have no data at all."""
    rows = run("""
        SELECT CAST(CAST(d AS DATE) AS VARCHAR) AS day
        FROM generate_series((SELECT CAST(MIN(log_ts) AS DATE) FROM logs),
                             (SELECT CAST(MAX(log_ts) AS DATE) FROM logs), INTERVAL 1 DAY) AS t(d)
        WHERE CAST(d AS DATE) NOT IN (SELECT DISTINCT CAST(log_ts AS DATE) FROM logs)
        ORDER BY 1""")
    return {"count": len(rows), "days": [r["day"] for r in rows], "cause": "unknown"}
