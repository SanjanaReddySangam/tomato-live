import os
from datetime import UTC, datetime
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from services.order_service.app.domain.entities import Order, OrderItem
from services.order_service.app.domain.orders import OrderStatus
from services.order_service.app.infrastructure.models import OrderModel
from services.order_service.app.repositories.postgres import PostgresOrderRepository


@pytest.fixture
def postgres_repository():
    database_url = os.getenv("ORDER_TEST_DATABASE_URL")

    if not database_url:
        pytest.skip("ORDER_TEST_DATABASE_URL is not configured.")

    engine = create_engine(database_url, pool_pre_ping=True)
    session_factory = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )
    repository = PostgresOrderRepository(session_factory)
    created_order_ids = []

    try:
        with engine.connect() as connection:
            connection.exec_driver_sql("SELECT 1")

        yield repository, created_order_ids

    finally:
        if created_order_ids:
            with session_factory.begin() as session:
                session.execute(
                    delete(OrderModel).where(
                        OrderModel.id.in_(created_order_ids)
                    )
                )

        engine.dispose()


def make_order(quantity: int = 2) -> Order:
    now = datetime.now(UTC)

    return Order(
        id=uuid4(),
        customer_id=uuid4(),
        restaurant_id=uuid4(),
        delivery_address="Hyderabad, Telangana",
        items=(
            OrderItem(
                product_id=uuid4(),
                quantity=quantity,
            ),
        ),
        status=OrderStatus.PLACED,
        created_at=now,
        updated_at=now,
    )


def test_postgres_repository_persists_and_retrieves_order(
    postgres_repository,
):
    repository, created_ids = postgres_repository
    order = make_order()
    created_ids.append(order.id)

    repository.create(order)
    retrieved = repository.get(order.id)

    assert retrieved == order
    assert retrieved is not None
    assert len(retrieved.items) == 1
    assert retrieved.items[0].quantity == 2


def test_postgres_repository_rejects_stale_status_update(
    postgres_repository,
):
    repository, created_ids = postgres_repository
    order = make_order()
    created_ids.append(order.id)

    repository.create(order)

    accepted = Order(
        **{
            **order.__dict__,
            "status": OrderStatus.ACCEPTED,
            "updated_at": datetime.now(UTC),
        }
    )

    result = repository.update_if_status(
        accepted,
        expected_status=OrderStatus.PLACED,
    )

    assert result is not None
    assert result.status == OrderStatus.ACCEPTED

    stale_update = Order(
        **{
            **order.__dict__,
            "status": OrderStatus.CANCELLED,
            "updated_at": datetime.now(UTC),
        }
    )

    rejected = repository.update_if_status(
        stale_update,
        expected_status=OrderStatus.PLACED,
    )

    assert rejected is None

    persisted = repository.get(order.id)
    assert persisted is not None
    assert persisted.status == OrderStatus.ACCEPTED


def test_postgres_repository_rolls_back_invalid_order_creation(
    postgres_repository,
):
    repository, _created_ids = postgres_repository
    order = make_order(quantity=0)

    with pytest.raises(IntegrityError):
        repository.create(order)

    assert repository.get(order.id) is None