CREATE TABLE IF NOT EXISTS vehicles_current (
    bike_id TEXT PRIMARY KEY,
    vehicle_type_id TEXT,
    lat DOUBLE PRECISION NOT NULL,
    lon DOUBLE PRECISION NOT NULL,
    battery_pct DOUBLE PRECISION,
    range_km DOUBLE PRECISION,
    is_disabled BOOLEAN,
    is_reserved BOOLEAN,
    available BOOLEAN,
    critical BOOLEAN,
    battery_level TEXT,
    last_reported TIMESTAMPTZ,
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS weather_current (
    id SERIAL PRIMARY KEY,
    observed_at TEXT,
    temperature DOUBLE PRECISION,
    humidity DOUBLE PRECISION,
    precipitation DOUBLE PRECISION,
    wind_speed DOUBLE PRECISION,
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS ingestion_log (
    id SERIAL PRIMARY KEY,
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    vehicles_count INTEGER,
    status TEXT NOT NULL,
    message TEXT
);