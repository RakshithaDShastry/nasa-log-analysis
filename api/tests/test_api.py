"""Checks against numbers already verified in the Hive queries."""
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_summary_rows():
    r = client.get("/summary").json()
    assert r["rows"] == 3461612
    assert r["first_request"].startswith("1995-07-01 00:00:01")
    assert r["days_with_data"] == 58


def test_status_200_matches_hive_q5():
    rows = {r["status"]: r for r in client.get("/status-codes").json()}
    assert rows[200]["requests"] == 3100522
    assert rows[200]["percent"] == 89.57


def test_hourly_matches_hive_q2():
    rows = {r["hour"]: r["requests"] for r in client.get("/requests/hourly").json()}
    assert rows[4] == 58990 and rows[15] == 230665


def test_busiest_day_and_missing_days():
    daily = {r["day"]: r["requests"] for r in client.get("/requests/daily").json()}
    assert daily["1995-07-13"] == 134203
    assert client.get("/missing-days").json()["days"] == ["1995-07-29", "1995-07-30", "1995-07-31", "1995-08-02"]


def test_bad_input_rejected():
    assert client.get("/top/hosts?limit=0").status_code == 422
    assert client.get("/requests/daily?start=1995-08-01&end=1995-07-01").status_code == 400
