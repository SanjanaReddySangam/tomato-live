from fastapi.testclient import TestClient

from services.order_service.app.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "order-service",
    }


def test_readiness_endpoint():
    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ready",
        "service": "order-service",
    }


def test_health_endpoint_uses_get():
    response = client.post("/health")

    assert response.status_code == 405


def test_readiness_endpoint_uses_get():
    response = client.post("/ready")

    assert response.status_code == 405
