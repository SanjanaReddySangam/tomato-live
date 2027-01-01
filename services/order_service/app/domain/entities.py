from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from services.order_service.app.domain.orders import OrderStatus


@dataclass(frozen=True)
class OrderItem:
    product_id: UUID
    quantity: int


@dataclass(frozen=True)
class Order:
    id: UUID
    customer_id: UUID
    restaurant_id: UUID
    delivery_address: str
    items: tuple[OrderItem, ...]
    status: OrderStatus
    created_at: datetime
    updated_at: datetime