from itertools import product

import pytest

from services.order_service.app.domain.orders import (
    InvalidOrderTransition,
    OrderStatus,
    allowed_next_statuses,
    transition_order,
)

EXPECTED_TRANSITIONS = {
    OrderStatus.PLACED: {
        OrderStatus.ACCEPTED,
        OrderStatus.CANCELLED,
    },
    OrderStatus.ACCEPTED: {
        OrderStatus.READY,
        OrderStatus.CANCELLED,
    },
    OrderStatus.READY: {
        OrderStatus.PICKED_UP,
        OrderStatus.CANCELLED,
    },
    OrderStatus.PICKED_UP: {
        OrderStatus.DELIVERED,
    },
    OrderStatus.DELIVERED: set(),
    OrderStatus.CANCELLED: set(),
}


@pytest.mark.parametrize(
    ("current", "target"),
    list(product(OrderStatus, repeat=2)),
)
def test_complete_transition_matrix(current, target):
    expected = EXPECTED_TRANSITIONS[current]

    if target in expected:
        assert transition_order(current, target) is target
    else:
        with pytest.raises(InvalidOrderTransition):
            transition_order(current, target)


@pytest.mark.parametrize(
    ("current", "expected"),
    list(EXPECTED_TRANSITIONS.items()),
)
def test_allowed_next_statuses_are_exact(current, expected):
    assert allowed_next_statuses(current) == frozenset(expected)


@pytest.mark.parametrize(
    ("current", "target"),
    [
        ("PLACED", OrderStatus.ACCEPTED),
        (OrderStatus.PLACED, "ACCEPTED"),
        (None, OrderStatus.ACCEPTED),
        (OrderStatus.PLACED, None),
    ],
)
def test_invalid_status_inputs_raise_domain_error(current, target):
    with pytest.raises(InvalidOrderTransition):
        transition_order(current, target)


@pytest.mark.parametrize(
    "current",
    ["PLACED", None],
)
def test_invalid_current_status_rejected_by_allowed_statuses(current):
    with pytest.raises(InvalidOrderTransition):
        allowed_next_statuses(current)