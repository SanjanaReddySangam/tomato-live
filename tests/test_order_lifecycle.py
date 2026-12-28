import pytest

from app.domain.orders import (
    InvalidOrderTransition,
    OrderStatus,
    allowed_next_statuses,
    transition_order,
)


@pytest.mark.parametrize(
    ("current", "target"),
    [
        (OrderStatus.PLACED, OrderStatus.ACCEPTED),
        (OrderStatus.ACCEPTED, OrderStatus.READY),
        (OrderStatus.READY, OrderStatus.PICKED_UP),
        (OrderStatus.PICKED_UP, OrderStatus.DELIVERED),
        (OrderStatus.PLACED, OrderStatus.CANCELLED),
        (OrderStatus.ACCEPTED, OrderStatus.CANCELLED),
        (OrderStatus.READY, OrderStatus.CANCELLED),
    ],
)
def test_allowed_transitions_return_target_status(
    current: OrderStatus, target: OrderStatus
) -> None:
    assert transition_order(current, target) is target


@pytest.mark.parametrize(
    ("current", "target"),
    [
        (OrderStatus.PLACED, OrderStatus.READY),
        (OrderStatus.ACCEPTED, OrderStatus.PICKED_UP),
        (OrderStatus.READY, OrderStatus.DELIVERED),
        (OrderStatus.PICKED_UP, OrderStatus.CANCELLED),
        (OrderStatus.DELIVERED, OrderStatus.CANCELLED),
        (OrderStatus.CANCELLED, OrderStatus.ACCEPTED),
        (OrderStatus.DELIVERED, OrderStatus.PLACED),
    ],
)
def test_forbidden_transitions_raise_domain_error(
    current: OrderStatus, target: OrderStatus
) -> None:
    with pytest.raises(InvalidOrderTransition):
        transition_order(current, target)


def test_delivered_and_cancelled_are_terminal() -> None:
    assert allowed_next_statuses(OrderStatus.DELIVERED) == frozenset()
    assert allowed_next_statuses(OrderStatus.CANCELLED) == frozenset()
