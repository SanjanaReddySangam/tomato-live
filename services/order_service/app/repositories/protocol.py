from typing import Protocol
from uuid import UUID

from services.order_service.app.domain.entities import Order
from services.order_service.app.domain.orders import OrderStatus


class OrderRepository(Protocol):
    def create(self, order: Order) -> Order: ...

    def get(self, order_id: UUID) -> Order | None: ...

    def update_if_status(
        self,
        order: Order,
        expected_status: OrderStatus,
    ) -> Order | None: ...