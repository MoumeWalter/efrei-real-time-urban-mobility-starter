from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from prometheus_fastapi_instrumentator import Instrumentator
from psycopg2.extras import RealDictCursor

from data_pipeline.load_postgres import get_connection
from data_pipeline.cassandra_query import run_query

app = FastAPI(title="Urban Mobility API", version="1.0.0")
Instrumentator().instrument(app).expose(app)


def query(sql: str, params: tuple = ()) -> list[dict]:
    try:
        conn = get_connection()
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Base indisponible: {exc}")
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, params)
            return [dict(r) for r in cur.fetchall()]
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Erreur SQL: {exc}")
    finally:
        conn.close()


def build_filters(battery_max, battery_min, range_min, available, vehicle_type):
    clauses, params = [], []
    if battery_max is not None:
        clauses.append("battery_pct < %s")
        params.append(battery_max)
    if battery_min is not None:
        clauses.append("battery_pct >= %s")
        params.append(battery_min)
    if range_min is not None:
        clauses.append("range_km >= %s")
        params.append(range_min)
    if available is not None:
        clauses.append("available = %s")
        params.append(available)
    if vehicle_type:
        clauses.append("vehicle_type_id = %s")
        params.append(vehicle_type)
    where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
    return where, tuple(params)


@app.get("/health")
def health():
    query("SELECT 1")
    return {"status": "ok"}


@app.get("/kpis")
def kpis():
    row = query("""
        SELECT count(*) AS total,
               count(*) FILTER (WHERE available) AS available,
               round(avg(battery_pct)::numeric, 1) AS avg_battery,
               count(*) FILTER (WHERE critical) AS critical,
               count(*) FILTER (WHERE is_disabled) AS disabled,
               count(*) FILTER (WHERE is_reserved) AS reserved,
               round(avg(range_km)::numeric, 1) AS avg_range_km
        FROM vehicles_current""")[0]
    return {
        k: (float(v) if v is not None and k.startswith("avg") else v)
        for k, v in row.items()
    }


@app.get("/vehicles")
def vehicles(
    battery_max: Optional[float] = Query(None, ge=0, le=100),
    battery_min: Optional[float] = Query(None, ge=0, le=100),
    range_min: Optional[float] = Query(None, ge=0),
    available: Optional[bool] = None,
    vehicle_type: Optional[str] = None,
    limit: int = Query(5000, ge=1, le=10000),
):
    where, params = build_filters(battery_max, battery_min, range_min, available, vehicle_type)
    rows = query(
        f"SELECT * FROM vehicles_current{where} ORDER BY battery_pct LIMIT %s",
        params + (limit,),
    )
    return {"count": len(rows), "items": rows}


@app.get("/stats/battery-distribution")
def battery_distribution():
    return query("""
        SELECT CASE WHEN battery_pct < 20 THEN 'critique'
                    WHEN battery_pct < 40 THEN 'faible' ELSE 'correct' END AS level,
               count(*) AS count
        FROM vehicles_current GROUP BY 1 ORDER BY 1""")


@app.get("/stats/range-distribution")
def range_distribution():
    return query("""
        SELECT (floor(range_km / 10) * 10)::int AS range_from_km, count(*) AS count
        FROM vehicles_current WHERE range_km IS NOT NULL GROUP BY 1 ORDER BY 1""")


@app.get("/stats/status")
def status():
    return query("""
        SELECT CASE WHEN is_disabled THEN 'desactive'
                    WHEN is_reserved THEN 'reserve' ELSE 'disponible' END AS status,
               count(*) AS count
        FROM vehicles_current GROUP BY 1 ORDER BY 1""")


@app.get("/last-ingestion")
def last_ingestion():
    rows = query("SELECT * FROM ingestion_log ORDER BY id DESC LIMIT 1")
    if not rows:
        raise HTTPException(status_code=404, detail="Aucune ingestion")
    return rows[0]


@app.get("/history/fleet")
def fleet_history(hours: int = Query(24, ge=1, le=720)):
    since = datetime.now(timezone.utc) - timedelta(hours=hours)
    rows = run_query(
        "SELECT day, snapshot_ts, total, available, critical, avg_battery, avg_range_km "
        "FROM fleet_snapshots WHERE snapshot_ts >= %s ALLOW FILTERING",
        (since,),
    )
    rows.sort(key=lambda r: r["snapshot_ts"])
    return {"count": len(rows), "items": rows}


@app.get("/history/vehicles/{bike_id}")
def vehicle_history(bike_id: str, limit: int = Query(100, ge=1, le=1000)):
    rows = run_query(
        "SELECT bike_id, snapshot_ts, lat, lon, battery_pct, range_km, available, critical "
        "FROM vehicle_snapshots WHERE bike_id = %s LIMIT %s",
        (bike_id, limit),
    )
    rows.sort(key=lambda r: r["snapshot_ts"], reverse=True)
    return {"count": len(rows), "items": rows}