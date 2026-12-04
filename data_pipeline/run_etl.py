import logging

from data_pipeline.extract import extract_vehicles, extract_weather
from data_pipeline.load_cassandra import get_session, write_fleet_snapshot, write_snapshots
from data_pipeline.load_postgres import (get_connection, init_schema, insert_weather,
                                         log_ingestion, upsert_vehicles)
from data_pipeline.transform import transform_vehicles, transform_weather

log = logging.getLogger(__name__)


def save_history(df) -> bool:
    cluster = None
    try:
        cluster, session = get_session()
        write_snapshots(session, df)
        write_fleet_snapshot(session, df)
        return True
    except Exception as exc:
        log.error("Ecriture Cassandra impossible: %s", exc)
        return False
    finally:
        if cluster:
            cluster.shutdown()


def run_once() -> int:
    conn = get_connection()
    try:
        init_schema(conn)
        try:
            df = transform_vehicles(extract_vehicles())
            n = upsert_vehicles(conn, df)
            insert_weather(conn, transform_weather(extract_weather()))
            ok = save_history(df)
            log_ingestion(conn, n, "ok" if ok else "ok_sans_historique")
            return n
        except Exception as exc:
            log_ingestion(conn, 0, "error", str(exc)[:500])
            raise
    finally:
        conn.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    print(f"{run_once()} véhicules chargés")