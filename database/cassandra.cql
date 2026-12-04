CREATE KEYSPACE IF NOT EXISTS mobility
  WITH replication = {'class': 'SimpleStrategy', 'replication_factor': 1};

CREATE TABLE IF NOT EXISTS mobility.vehicle_snapshots (
    bike_id text,
    snapshot_ts timestamp,
    lat double,
    lon double,
    battery_pct double,
    range_km double,
    available boolean,
    critical boolean,
    PRIMARY KEY ((bike_id), snapshot_ts)
) WITH CLUSTERING ORDER BY (snapshot_ts DESC);

CREATE TABLE IF NOT EXISTS mobility.fleet_snapshots (
    day text,
    snapshot_ts timestamp,
    total int,
    available int,
    critical int,
    avg_battery double,
    avg_range_km double,
    PRIMARY KEY ((day), snapshot_ts)
) WITH CLUSTERING ORDER BY (snapshot_ts DESC);