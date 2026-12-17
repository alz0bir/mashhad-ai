from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_returns_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "api"}


def test_ready_is_explicitly_process_only():
    response = client.get("/ready")
    assert response.status_code == 200
    assert response.json()["checks"] == "process-only"
