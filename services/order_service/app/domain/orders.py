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
    OrderStatus.PLACED: frozenset({
        OrderStatus.ACCEPTED,
        OrderStatus.CANCELLED,
    }),
    OrderStatus.ACCEPTED: frozenset({
        OrderStatus.READY,
        OrderStatus.CANCELLED,
    }),
    OrderStatus.READY: frozenset({
        OrderStatus.PICKED_UP,
        OrderStatus.CANCELLED,
    }),
    OrderStatus.PICKED_UP: frozenset({
        OrderStatus.DELIVERED,
    }),
    OrderStatus.DELIVERED: frozenset(),
    OrderStatus.CANCELLED: frozenset(),
}


def _validate_status(status: object) -> None:
    if not isinstance(status, OrderStatus):
        raise InvalidOrderTransition(
            f"Invalid order status: {status!r}."
        )


def transition_order(
    current: OrderStatus,
    target: OrderStatus,
) -> OrderStatus:
    """Validate an order transition and return its target state."""
    _validate_status(current)
    _validate_status(target)

    if target not in _ALLOWED_TRANSITIONS[current]:
        raise InvalidOrderTransition(
            f"Cannot transition an order from {current.value} "
            f"to {target.value}."
        )

    return target


def allowed_next_statuses(
    current: OrderStatus,
) -> frozenset[OrderStatus]:
    """Return all permitted next states for an order."""
    _validate_status(current)
    return _ALLOWED_TRANSITIONS[current]