# Architecture

## Scope

Tomato Live models the backend of a small food-delivery network. The first version is a modular monolith: one deployable API with clear domain boundaries. This avoids premature microservice complexity while keeping dispatch and lifecycle logic independently testable.

## Components

- **HTTP layer:** FastAPI routes, request/response schemas, and dependency wiring.
- **Order domain:** order creation, idempotency, lifecycle transitions, and status history.
- **Rider domain:** rider availability, last-known coordinates, and freshness checks.
- **Dispatch domain:** candidate filtering, explainable scoring, offer expiry, and acceptance.
- **Persistence:** PostgreSQL transactions and constraints are authoritative for durable invariants.
- **Ephemeral coordination:** Redis may support short-lived locks, queues, and caches. It must not become the only record of an assignment.
- **Realtime:** SSE streams publish committed order events to tracking clients.
- **Workers:** background tasks handle expiry and retryable work.
- **Support:** controlled tools read application facts; an optional local model may phrase grounded results.

## Initial invariants

1. An order follows an explicitly allowed state transition.
2. A rider cannot accept an offer for an order that is not eligible for assignment.
3. An order has at most one active rider assignment.
4. An expired offer cannot be accepted.
5. A rider with stale location data is not treated as currently available.
6. Payment events are authenticated before they can affect order state.
7. Retried create-order requests with the same idempotency key do not create duplicate orders.

## Dispatch direction

Candidate eligibility is a hard filter (online, fresh location, capacity, compatible status). Eligible candidates are then ranked using normalized features such as travel distance, workload, capacity fit, and reliability. The engine will return both a score and a reason breakdown. We will compare it against a nearest-eligible-rider baseline using a reproducible simulator.

## Event and transaction boundary

A state change should be committed before it is published to realtime clients. The implementation will prefer a transactional outbox if asynchronous event delivery introduces a reliability gap. SSE is a delivery mechanism, not the source of truth; clients can reconnect and fetch the current order snapshot.

## Open decisions

- Exact coordinate-distance model and whether routing estimates are available.
- Whether Redis is required for the first local milestone.
- Outbox implementation and worker retry policy.
- Dispatch feature weights, which must be tuned against measured outcomes rather than guessed.
