import sys
from unittest.mock import MagicMock

import pytest

# On ne mock pas tout le package cassandra (sinon cassandra.io n'est plus importable).
# On mock uniquement les symboles utilisés par cassandra_query / main.
import cassandra.cluster
import cassandra.query

sys.modules["cassandra.cluster"] = MagicMock()
sys.modules["cassandra.query"] = MagicMock()


@pytest.fixture
def client():
    from fastapi.testclient import TestClient
    from backend.main import app
    return TestClient(app)


@pytest.fixture
def mock_cassandra(monkeypatch):
    from backend import main as api_main
    monkeypatch.setattr(api_main, "run_query",
                        lambda cql, params=(): [{"snapshot_ts": "2026-12-04T11:13:40Z",
                                                 "total": 4960, "available": 4960,
                                                 "critical": 486, "avg_battery": 53.7,
                                                 "avg_range_km": 39.4, "day": "2026-12-04"}])