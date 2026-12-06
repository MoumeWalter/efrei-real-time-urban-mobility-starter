import os

import pandas as pd
import psycopg2
from dotenv import load_dotenv
from psycopg2.extras import execute_values

load_dotenv()

SCHEMA_PATH = os.path.join(os.path.dirname(__file__), "..", "database", "schema.sql")

COLS = ["bike_id", "vehicle_type_id", "lat", "lon", "battery_pct", "range_km",
        "is_disabled", "is_reserved", "available", "critical", "battery_level",
        "last_reported"]


def get_connection():
    database_url = os.getenv("DATABASE_URL")
    if database_url:
        return psycopg2.connect(database_url)
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        dbname=os.getenv("POSTGRES_DB", "mobility"),
        user=os.getenv("POSTGRES_USER", "postgres"),
        password=os.getenv("POSTGRES_PASSWORD", ""),
    )


def init_schema(conn, path: str = SCHEMA_PATH) -> None:
    with open(path, encoding="utf-8") as f, conn.cursor() as cur:
        cur.execute(f.read())
    conn.commit()


def upsert_vehicles(conn, df: pd.DataFrame) -> int:
    if df.empty:
        return 0
    rows = [
        tuple(None if pd.isna(v) else (v.item() if hasattr(v, "item") else v)
              for v in (str(r[c]) if c == "battery_level" and not pd.isna(r[c]) else r[c]
                        for c in COLS))
        for _, r in df.iterrows()
    ]
    sql = f"""
        INSERT INTO vehicles_current ({", ".join(COLS)}) VALUES %s
        ON CONFLICT (bike_id) DO UPDATE SET
        {", ".join(f"{c}=EXCLUDED.{c}" for c in COLS if c != "bike_id")},
        ingested_at = now()
    """
    with conn.cursor() as cur:
        execute_values(cur, sql, rows)
    conn.commit()
    return len(rows)


def insert_weather(conn, w: dict | None) -> None:
    if not w:
        return
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO weather_current (observed_at, temperature, humidity, precipitation, wind_speed)"
            " VALUES (%(time)s, %(temperature)s, %(humidity)s, %(precipitation)s, %(wind_speed)s)", w)
    conn.commit()


def log_ingestion(conn, count: int, status: str, message: str = "") -> None:
    with conn.cursor() as cur:
        cur.execute("INSERT INTO ingestion_log (vehicles_count, status, message) VALUES (%s,%s,%s)",
                    (count, status, message))
    conn.commit()