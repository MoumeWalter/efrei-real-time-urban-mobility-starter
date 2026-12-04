from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from backend import main

client = TestClient(main.app)


def test_health():
    with patch.object(main, "query", return_value=[{"?column?": 1}]):
        assert client.get("/health").json() == {"status": "ok"}


def test_kpis():
    row = {"total": 2, "available": 1, "avg_battery": 50.5, "critical": 1,
           "disabled": 0, "reserved": 1, "avg_range_km": 20.0}
    with patch.object(main, "query", return_value=[row]):
        data = client.get("/kpis").json()
    assert data["total"] == 2 and data["avg_battery"] == 50.5


def test_vehicles_filters():
    with patch.object(main, "query", return_value=[{"bike_id": "a"}]) as q:
        r = client.get("/vehicles?battery_max=20&available=true&vehicle_type=dott_bicycle&range_min=5")
    assert r.json()["count"] == 1
    sql, params = q.call_args[0]
    assert "battery_pct < %s" in sql and "available = %s" in sql
    assert params[:4] == (20.0, 5.0, True, "dott_bicycle")


def test_vehicles_invalid_param():
    assert client.get("/vehicles?battery_max=500").status_code == 422


def test_stats_endpoints():
    with patch.object(main, "query", return_value=[{"level": "critique", "count": 1}]):
        for url in ("/stats/battery-distribution", "/stats/range-distribution", "/stats/status"):
            assert client.get(url).status_code == 200


def test_last_ingestion():
    with patch.object(main, "query", return_value=[{"id": 1, "status": "ok"}]):
        assert client.get("/last-ingestion").json()["status"] == "ok"
    with patch.object(main, "query", return_value=[]):
        assert client.get("/last-ingestion").status_code == 404


def test_query_db_down():
    with patch.object(main, "get_connection", side_effect=Exception("down")):
        with pytest.raises(main.HTTPException) as e:
            main.query("SELECT 1")
        assert e.value.status_code == 503

def test_fleet_history(client, mock_cassandra):
    resp = client.get("/history/fleet?hours=24")
    assert resp.status_code == 200
    data = resp.json()
    assert "count" in data and "items" in data


def test_vehicle_history(client, mock_cassandra):
    resp = client.get("/history/vehicles/a?limit=10")
    assert resp.status_code == 200
    data = resp.json()
    assert "count" in data and "items" in data