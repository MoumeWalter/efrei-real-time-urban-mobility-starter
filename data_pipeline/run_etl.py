import logging

from data_pipeline.extract import extract_vehicles, extract_weather
from data_pipeline.load_postgres import (get_connection, init_schema, insert_weather,
                                         log_ingestion, upsert_vehicles)
from data_pipeline.transform import transform_vehicles, transform_weather

log = logging.getLogger(__name__)


def run_once() -> int:
    conn = get_connection()
    try:
        init_schema(conn)
        try:
            df = transform_vehicles(extract_vehicles())
            n = upsert_vehicles(conn, df)
            insert_weather(conn, transform_weather(extract_weather()))
            log_ingestion(conn, n, "ok")
            return n
        except Exception as exc:
            log_ingestion(conn, 0, "error", str(exc)[:500])
            raise
    finally:
        conn.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    print(f"{run_once()} véhicules chargés")