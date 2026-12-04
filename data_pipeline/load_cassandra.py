import os
from datetime import datetime, timezone

import pandas as pd
from cassandra import ConsistencyLevel
from cassandra.cluster import Cluster
from cassandra.query import BatchStatement

try:
    from cassandra.io.geventreactor import GeventConnection
except Exception:
    GeventConnection = None

KEYSPACE = os.getenv("CASSANDRA_KEYSPACE", "mobility")


def get_session():
    hosts = os.getenv("CASSANDRA_HOSTS", "localhost").split(",")
    port = int(os.getenv("CASSANDRA_PORT", "9042"))
    kwargs = {"connection_class": GeventConnection} if GeventConnection else {}
    cluster = Cluster(hosts, port=port, **kwargs)
    return cluster, cluster.connect(KEYSPACE)


def write_snapshots(session, df: pd.DataFrame, ts: datetime | None = None,
                    consistency=ConsistencyLevel.LOCAL_ONE) -> int:
    if df.empty:
        return 0
    ts = ts or datetime.now(timezone.utc)
    ins = session.prepare(
        "INSERT INTO vehicle_snapshots (bike_id, snapshot_ts, lat, lon, battery_pct,"
        " range_km, available, critical) VALUES (?,?,?,?,?,?,?,?)")
    ins.consistency_level = consistency
    for start in range(0, len(df), 50):
        batch = BatchStatement(consistency_level=consistency)
        for r in df.iloc[start:start + 50].itertuples():
            batch.add(ins, (r.bike_id, ts, float(r.lat), float(r.lon), float(r.battery_pct),
                            None if pd.isna(r.range_km) else float(r.range_km),
                            bool(r.available), bool(r.critical)))
        session.execute(batch)
    return len(df)


def write_fleet_snapshot(session, df: pd.DataFrame, ts: datetime | None = None) -> None:
    if df.empty:
        return
    ts = ts or datetime.now(timezone.utc)
    session.execute(
        "INSERT INTO fleet_snapshots (day, snapshot_ts, total, available, critical,"
        " avg_battery, avg_range_km) VALUES (%s,%s,%s,%s,%s,%s,%s)",
        (ts.strftime("%Y-%m-%d"), ts, len(df), int(df["available"].sum()),
         int(df["critical"].sum()), float(df["battery_pct"].mean()),
         float(df["range_km"].mean())))