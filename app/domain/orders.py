from enum import StrEnum


class OrderStatus(StrEnum):
    PLACED = "PLACED"
    ACCEPTED = "ACCEPTED"
    READY = "READY"
    PICKED_UP = "PICKED_UP"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"


class InvalidOrderTransition(ValueError):
    """Raised when an order is asked to move to a forbidden state."""


_ALLOWED_TRANSITIONS: dict[OrderStatus, frozenset[OrderStatus]] = {
    OrderStatus.PLACED: frozenset({OrderStatus.ACCEPTED, OrderStatus.CANCELLED}),
    OrderStatus.ACCEPTED: frozenset({OrderStatus.READY, OrderStatus.CANCELLED}),
    OrderStatus.READY: frozenset({OrderStatus.PICKED_UP, OrderStatus.CANCELLED}),
    OrderStatus.PICKED_UP: frozenset({OrderStatus.DELIVERED}),
    OrderStatus.DELIVERED: frozenset(),
    OrderStatus.CANCELLED: frozenset(),
}


def transition_order(current: OrderStatus, target: OrderStatus) -> OrderStatus:
    """Validate a state change and return the new status.

    Cancellation is allowed before pickup. Delivered and cancelled orders are
    terminal. This pure function deliberately has no database or HTTP concerns.
    """
    if target not in _ALLOWED_TRANSITIONS[current]:
        raise InvalidOrderTransition(
            f"Cannot transition an order from {current.value} to {target.value}."
        )
    return target


def allowed_next_statuses(current: OrderStatus) -> frozenset[OrderStatus]:
    """Expose valid next states for API validation and client documentation."""
    return _ALLOWED_TRANSITIONS[current]
