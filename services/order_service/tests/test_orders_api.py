from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from services.order_service.app import main
from services.order_service.app.application.orders import build_order_service
from services.order_service.app.main import app


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(main, "order_service", build_order_service())
    return TestClient(app)


@pytest.fixture
def valid_payload():
    return {
        "customer_id": str(uuid4()),
        "restaurant_id": str(uuid4()),
        "delivery_address": "12 Main Street, Hyderabad",
        "items": [
            {
                "product_id": str(uuid4()),
                "quantity": 2,
            }
        ],
    }


def test_create_order_returns_created_order(client, valid_payload):
    response = client.post("/orders", json=valid_payload)

    assert response.status_code == 201

    body = response.json()
    assert body["customer_id"] == valid_payload["customer_id"]
    assert body["restaurant_id"] == valid_payload["restaurant_id"]
    assert body["delivery_address"] == valid_payload["delivery_address"]
    assert body["items"] == valid_payload["items"]
    assert body["status"] == "PLACED"
    assert UUID(body["id"])
    assert response.headers["location"] == f"/orders/{body['id']}"


def test_created_order_can_be_retrieved(client, valid_payload):
    created = client.post("/orders", json=valid_payload).json()

    response = client.get(f"/orders/{created['id']}")

    assert response.status_code == 200
    assert response.json() == created


@pytest.mark.parametrize(
    "invalid_payload",
    [
        {},
        {"customer_id": "not-a-uuid"},
        {"customer_id": str(uuid4()), "restaurant_id": "not-a-uuid"},
        {
            "customer_id": str(uuid4()),
            "restaurant_id": str(uuid4()),
            "delivery_address": "12 Main Street",
            "items": [],
        },
        {
            "customer_id": str(uuid4()),
            "restaurant_id": str(uuid4()),
            "delivery_address": "12 Main Street",
            "items": [
                {"product_id": str(uuid4()), "quantity": 0}
            ],
        },
        {
            "customer_id": str(uuid4()),
            "restaurant_id": str(uuid4()),
            "delivery_address": "12 Main Street",
            "items": [
                {"product_id": str(uuid4()), "quantity": 100}
            ],
        },
    ],
)
def test_invalid_order_payload_returns_422(client, invalid_payload):
    response = client.post("/orders", json=invalid_payload)

    assert response.status_code == 422


def test_unknown_order_returns_404(client):
    response = client.get(f"/orders/{uuid4()}")

    assert response.status_code == 404
    assert response.json()["detail"]


def test_malformed_order_id_returns_422(client):
    response = client.get("/orders/not-a-uuid")

    assert response.status_code == 422


def test_valid_status_transition_returns_updated_order(client, valid_payload):
    created = client.post("/orders", json=valid_payload).json()

    response = client.patch(
        f"/orders/{created['id']}/status",
        json={"status": "ACCEPTED"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "ACCEPTED"
    assert response.json()["id"] == created["id"]


def test_invalid_status_transition_returns_409(client, valid_payload):
    created = client.post("/orders", json=valid_payload).json()

    response = client.patch(
        f"/orders/{created['id']}/status",
        json={"status": "DELIVERED"},
    )

    assert response.status_code == 409
    assert "Cannot transition" in response.json()["detail"]


def test_status_update_for_unknown_order_returns_404(client):
    response = client.patch(
        f"/orders/{uuid4()}/status",
        json={"status": "ACCEPTED"},
    )

    assert response.status_code == 404


def test_unknown_status_value_returns_422(client, valid_payload):
    created = client.post("/orders", json=valid_payload).json()

    response = client.patch(
        f"/orders/{created['id']}/status",
        json={"status": "ON_THE_WAY"},
    )

    assert response.status_code == 422


def test_delivered_order_cannot_be_changed(client, valid_payload):
    created = client.post("/orders", json=valid_payload).json()
    order_id = created["id"]

    for next_status in ("ACCEPTED", "READY", "PICKED_UP", "DELIVERED"):
        response = client.patch(
            f"/orders/{order_id}/status",
            json={"status": next_status},
        )
        assert response.status_code == 200

    response = client.patch(
        f"/orders/{order_id}/status",
        json={"status": "CANCELLED"},
    )

    assert response.status_code == 409
    assert client.get(f"/orders/{order_id}").json()["status"] == "DELIVERED"


def test_order_items_are_immutable_in_response_shape(client, valid_payload):
    created = client.post("/orders", json=valid_payload).json()

    assert len(created["items"]) == 1
    assert created["items"][0]["quantity"] == 2