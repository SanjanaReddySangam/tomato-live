from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.orm import Session, selectinload, sessionmaker

from services.order_service.app.domain.entities import Order, OrderItem
from services.order_service.app.domain.orders import OrderStatus
from services.order_service.app.infrastructure.models import (
    OrderItemModel,
    OrderModel,
)


class PostgresOrderRepository:
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    @staticmethod
    def _to_domain(model: OrderModel) -> Order:
        return Order(
            id=model.id,
            customer_id=model.customer_id,
            restaurant_id=model.restaurant_id,
            delivery_address=model.delivery_address,
            items=tuple(
                OrderItem(
                    product_id=item.product_id,
                    quantity=item.quantity,
                )
                for item in model.items
            ),
            status=OrderStatus(model.status),
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    def create(self, order: Order) -> Order:
        with self._session_factory.begin() as session:
            model = OrderModel(
                id=order.id,
                customer_id=order.customer_id,
                restaurant_id=order.restaurant_id,
                delivery_address=order.delivery_address,
                status=order.status.value,
                created_at=order.created_at,
                updated_at=order.updated_at,
                items=[
                    OrderItemModel(
                        product_id=item.product_id,
                        quantity=item.quantity,
                    )
                    for item in order.items
                ],
            )

            session.add(model)
            session.flush()

            return self._to_domain(model)

    def get(self, order_id: UUID) -> Order | None:
        with self._session_factory() as session:
            statement = (
                select(OrderModel)
                .options(selectinload(OrderModel.items))
                .where(OrderModel.id == order_id)
            )

            model = session.scalar(statement)

            if model is None:
                return None

            return self._to_domain(model)

    def update_if_status(
        self,
        order: Order,
        expected_status: OrderStatus,
    ) -> Order | None:
        with self._session_factory.begin() as session:
            statement = (
                update(OrderModel)
                .where(
                    OrderModel.id == order.id,
                    OrderModel.status == expected_status.value,
                )
                .values(
                    status=order.status.value,
                    updated_at=order.updated_at,
                )
                .returning(OrderModel.id)
            )

            updated_id = session.scalar(statement)

            if updated_id is None:
                return None

            session.flush()

            select_statement = (
                select(OrderModel)
                .options(selectinload(OrderModel.items))
                .where(OrderModel.id == updated_id)
            )

            model = session.scalar(select_statement)

            if model is None:
                return None

            return self._to_domain(model)