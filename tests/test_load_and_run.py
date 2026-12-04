from unittest.mock import MagicMock, patch

import pytest

from data_pipeline import load_postgres as lp
from data_pipeline import run_etl
from data_pipeline.transform import transform_vehicles


def make_df():
    return transform_vehicles([{
        "bike_id": "a", "lat": 48.85, "lon": 2.35, "current_fuel_percent": 0.5,
        "current_range_meters": 30000, "is_disabled": False, "is_reserved": False,
        "last_reported": 1796374727, "vehicle_type_id": "dott_bicycle"}])


def fake_conn():
    conn = MagicMock()
    conn.cursor.return_value.__enter__.return_value = MagicMock()
    return conn


def test_upsert_empty():
    assert lp.upsert_vehicles(fake_conn(), make_df().iloc[0:0]) == 0


def test_upsert_rows():
    conn = fake_conn()
    with patch("data_pipeline.load_postgres.execute_values") as ev:
        assert lp.upsert_vehicles(conn, make_df()) == 1
        ev.assert_called_once()
    conn.commit.assert_called()


def test_insert_weather_and_log():
    conn = fake_conn()
    lp.insert_weather(conn, None)
    lp.insert_weather(conn, {"time": "t", "temperature": 1, "humidity": 2,
                             "precipitation": 0, "wind_speed": 3})
    lp.log_ingestion(conn, 1, "ok")
    assert conn.commit.call_count == 2


def test_init_schema(tmp_path):
    p = tmp_path / "s.sql"
    p.write_text("SELECT 1;")
    conn = fake_conn()
    lp.init_schema(conn, str(p))
    conn.commit.assert_called_once()


def test_get_connection():
    with patch("data_pipeline.load_postgres.psycopg2.connect") as c:
        lp.get_connection()
        c.assert_called_once()


def test_run_once_ok():
    with patch.object(run_etl, "get_connection", return_value=fake_conn()), \
         patch.object(run_etl, "init_schema"), \
         patch.object(run_etl, "extract_vehicles", return_value=[]), \
         patch.object(run_etl, "extract_weather", return_value={}), \
         patch.object(run_etl, "upsert_vehicles", return_value=0), \
         patch.object(run_etl, "insert_weather"), \
         patch.object(run_etl, "save_history", return_value=True), \
         patch.object(run_etl, "log_ingestion") as log:
        assert run_etl.run_once() == 0
        log.assert_called_with(run_etl.get_connection.return_value, 0, "ok")


def test_run_once_without_history():
    with patch.object(run_etl, "get_connection", return_value=fake_conn()), \
         patch.object(run_etl, "init_schema"), \
         patch.object(run_etl, "extract_vehicles", return_value=[]), \
         patch.object(run_etl, "extract_weather", return_value={}), \
         patch.object(run_etl, "upsert_vehicles", return_value=0), \
         patch.object(run_etl, "insert_weather"), \
         patch.object(run_etl, "save_history", return_value=False), \
         patch.object(run_etl, "log_ingestion") as log:
        assert run_etl.run_once() == 0
        assert log.call_args[0][2] == "ok_sans_historique"


def test_run_once_error():
    with patch.object(run_etl, "get_connection", return_value=fake_conn()), \
         patch.object(run_etl, "init_schema"), \
         patch.object(run_etl, "extract_vehicles", side_effect=RuntimeError("x")), \
         patch.object(run_etl, "save_history", return_value=True), \
         patch.object(run_etl, "log_ingestion") as log:
        with pytest.raises(RuntimeError):
            run_etl.run_once()
        assert log.call_args[0][2] == "error"