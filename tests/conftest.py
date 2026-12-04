import sys
from unittest.mock import MagicMock

import pytest

for name in ("cassandra", "cassandra.cluster", "cassandra.query"):
    sys.modules[name] = MagicMock()

@pytest.fixture
def client():
    from fastapi.testclient import TestClient
    from backend.main import app
    return TestClient(app)

@pytest.fixture
def mock_cassandra(monkeypatch):
    from backend import main as api_main
    monkeypatch.setattr(api_main, "cassandra_query",
                        lambda cql, params=(): [{"snapshot_ts": "2026-12-04T11:13:40Z",
                                                 "total": 4960, "available": 4960,
                                                 "critical": 486, "avg_battery": 53.7,
                                                 "avg_range_km": 39.4, "day": "2026-12-04"}])