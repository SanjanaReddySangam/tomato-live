from dataclasses import replace
from datetime import UTC, datetime
from uuid import UUID, uuid4

from services.order_service.app.domain.entities import Order, OrderItem
from services.order_service.app.domain.orders import (
    InvalidOrderTransition,
    OrderStatus,
    transition_order,
)
from services.order_service.app.repositories.orders import InMemoryOrderRepository
from services.order_service.app.repositories.protocol import OrderRepository
from services.order_service.app.schemas.orders import OrderCreate


class OrderNotFoundError(Exception):
    """Raised when an order does not exist."""


class OrderStatusConflictError(Exception):
    """Raised when an order status transition cannot be applied."""


class OrderApplicationService:
    def __init__(self, repository: OrderRepository) -> None:
        self._repository = repository

    def create_order(self, request: OrderCreate) -> Order:
        now = datetime.now(UTC)

        order = Order(
            id=uuid4(),
            customer_id=request.customer_id,
            restaurant_id=request.restaurant_id,
            delivery_address=request.delivery_address,
            items=tuple(
                OrderItem(
                    product_id=item.product_id,
                    quantity=item.quantity,
                )
                for item in request.items
            ),
            status=OrderStatus.PLACED,
            created_at=now,
            updated_at=now,
        )

        return self._repository.create(order)

    def get_order(self, order_id: UUID) -> Order:
        order = self._repository.get(order_id)

        if order is None:
            raise OrderNotFoundError(f"Order {order_id} was not found.")

        return order

    def update_status(self, order_id: UUID, target: OrderStatus) -> Order:
        order = self.get_order(order_id)

        try:
            new_status = transition_order(order.status, target)
        except InvalidOrderTransition as exc:
            raise OrderStatusConflictError(str(exc)) from exc

        updated_order = replace(
            order,
            status=new_status,
            updated_at=datetime.now(UTC),
        )

        updated = self._repository.update_if_status(
            updated_order,
            expected_status=order.status,
        )

        if updated is None:
            raise OrderStatusConflictError(
                f"Order {order_id} changed while the update was being processed."
            )

        return updated


def build_order_service() -> OrderApplicationService:
    return OrderApplicationService(InMemoryOrderRepository())