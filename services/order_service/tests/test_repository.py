from dataclasses import replace
from datetime import UTC, datetime
from uuid import uuid4

from services.order_service.app.domain.entities import Order
from services.order_service.app.domain.orders import OrderStatus
from services.order_service.app.repositories.orders import InMemoryOrderRepository


def test_repository_rejects_update_when_status_has_changed():
    repository = InMemoryOrderRepository()
    now = datetime.now(UTC)

    order = Order(
        id=uuid4(),
        customer_id=uuid4(),
        restaurant_id=uuid4(),
        delivery_address="12 Main Street, Hyderabad",
        items=(),
        status=OrderStatus.PLACED,
        created_at=now,
        updated_at=now,
    )

    repository.create(order)

    first_update = replace(order, status=OrderStatus.ACCEPTED)
    assert repository.update_if_status(
        first_update,
        expected_status=OrderStatus.PLACED,
    ) == first_update

    stale_update = replace(order, status=OrderStatus.CANCELLED)
    assert repository.update_if_status(
        stale_update,
        expected_status=OrderStatus.PLACED,
    ) is None

    assert repository.get(order.id).status == OrderStatus.ACCEPTED