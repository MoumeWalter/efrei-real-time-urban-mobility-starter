from fastapi.testclient import TestClient

from backend.main import app


def test_metrics_endpoint_exposes_prometheus_format():
    client = TestClient(app)
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "http_requests_total" in response.text or "http_request" in response.text
