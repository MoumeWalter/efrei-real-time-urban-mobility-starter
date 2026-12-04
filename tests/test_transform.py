from data_pipeline.transform import transform_vehicles, transform_weather

def bike(**kw):
    base = {"bike_id": "a", "lat": 48.85, "lon": 2.35, "current_fuel_percent": 0.88,
            "current_range_meters": 67562, "is_disabled": False, "is_reserved": False,
            "last_reported": 1796374727, "vehicle_type_id": "dott_bicycle"}
    return {**base, **kw}

def test_unit_conversion():
    df = transform_vehicles([bike()])
    assert df.loc[0, "battery_pct"] == 88.0
    assert df.loc[0, "range_km"] == 67.56

def test_critical_flag():
    df = transform_vehicles([bike(current_fuel_percent=0.16)])
    assert bool(df.loc[0, "critical"]) is True

def test_duplicates_and_outliers():
    df = transform_vehicles([bike(), bike(), bike(bike_id="b", lat=10.0)])
    assert len(df) == 1

def test_availability_rule():
    df = transform_vehicles([bike(is_reserved=True)])
    assert bool(df.loc[0, "available"]) is False

def test_empty_and_weather():
    assert transform_vehicles([]).empty
    assert transform_weather({}) is None
    assert transform_weather({"current": {"temperature_2m": 5.6}})["temperature"] == 5.6