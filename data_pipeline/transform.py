import pandas as pd

PARIS_LAT = (48.7, 49.0)
PARIS_LON = (2.1, 2.6)
CRITICAL_THRESHOLD = 20.0

COLUMNS = ["bike_id", "vehicle_type_id", "lat", "lon", "battery_pct",
           "range_km", "is_disabled", "is_reserved", "last_reported"]


def transform_vehicles(bikes: list[dict]) -> pd.DataFrame:
    """Normalise les véhicules GBFS: types, bornes, doublons, unités."""
    if not bikes:
        return pd.DataFrame(columns=COLUMNS + ["available", "critical", "battery_level"])

    df = pd.DataFrame(bikes)
    for col in ("current_fuel_percent", "current_range_meters", "lat", "lon", "last_reported"):
        if col not in df:
            df[col] = None
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["bike_id", "lat", "lon"])
    df = df[df["lat"].between(*PARIS_LAT) & df["lon"].between(*PARIS_LON)]

    df["battery_pct"] = (df["current_fuel_percent"] * 100).round(1)
    df["range_km"] = (df["current_range_meters"] / 1000).round(2)
    df = df[df["battery_pct"].between(0, 100)]
    df = df[df["range_km"].between(0, 150) | df["range_km"].isna()]

    df["is_disabled"] = df.get("is_disabled", False).fillna(False).astype(bool)
    df["is_reserved"] = df.get("is_reserved", False).fillna(False).astype(bool)
    df["last_reported"] = pd.to_datetime(df["last_reported"], unit="s", utc=True)

    df = df.sort_values("last_reported").drop_duplicates("bike_id", keep="last")
    df["available"] = ~df["is_disabled"] & ~df["is_reserved"]
    df["critical"] = df["battery_pct"] < CRITICAL_THRESHOLD
    df["battery_level"] = pd.cut(df["battery_pct"], [-0.1, 20, 40, 100.1],
                                 labels=["critique", "faible", "correct"], right=False)
    return df[COLUMNS + ["available", "critical", "battery_level"]].reset_index(drop=True)


def transform_weather(payload: dict) -> dict | None:
    cur = (payload or {}).get("current")
    if not cur:
        return None
    return {
        "time": cur.get("time"),
        "temperature": cur.get("temperature_2m"),
        "humidity": cur.get("relative_humidity_2m"),
        "precipitation": cur.get("precipitation"),
        "wind_speed": cur.get("wind_speed_10m"),
    }