# Order lifecycle

## State machine

```text
PLACED -> ACCEPTED -> READY -> PICKED_UP -> DELIVERED
   |          |         |
   +----------+---------+----> CANCELLED
```

Cancellation is allowed before pickup in the initial domain model. Once an order is picked up, cancellation is not a valid transition in this simplified workflow. Delivered and cancelled are terminal states.

## Why model this explicitly?

Without a state machine, handlers can accidentally permit nonsensical updates—for example, moving directly from PLACED to DELIVERED. A central transition function makes the rule testable without starting FastAPI or connecting to a database.

## Current boundary

The transition function validates a proposed change but does not persist it, authorize the actor, or check payment. Those concerns belong in the application service and persistence layer. In particular, the API must not expose this function as proof that an order has been paid or assigned.

## Tests

The test suite covers valid forward transitions, cancellation before pickup, invalid jumps, and terminal states.
