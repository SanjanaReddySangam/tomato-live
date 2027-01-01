from threading import Lock
from uuid import UUID

from services.order_service.app.domain.entities import Order
from services.order_service.app.domain.orders import OrderStatus


class InMemoryOrderRepository:
    """Temporary development repository. Data is lost on process restart."""

    def __init__(self) -> None:
        self._orders: dict[UUID, Order] = {}
        self._lock = Lock()

    def create(self, order: Order) -> Order:
        with self._lock:
            self._orders[order.id] = order
            return order

    def get(self, order_id: UUID) -> Order | None:
        with self._lock:
            return self._orders.get(order_id)

    def update_if_status(
        self,
        order: Order,
        expected_status: OrderStatus,
    ) -> Order | None:
        """Update only if the order still has the expected status."""
        with self._lock:
            current = self._orders.get(order.id)

            if current is None or current.status != expected_status:
                return None

            self._orders[order.id] = order
            return order