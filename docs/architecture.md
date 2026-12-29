# Architecture

## Decision

Tomato Live will use independently deployable microservices. This is an intentional engineering and learning choice: the project will demonstrate service ownership, network boundaries, asynchronous messaging, and failure handling. We will keep the number of services small and split along meaningful business capabilities.

## Service boundaries

| Service | Responsibility | Data it owns |
|---|---|---|
| API Gateway | Public entry point, routing and cross-cutting request controls | No business data |
| Order Service | Order creation, idempotency and lifecycle | Orders and order history |
| Rider Service | Rider profiles, availability and location ingestion | Rider state and latest locations |
| Dispatch Service | Candidate selection, scoring, offers and assignment workflow | Offers and assignment decisions |
| Tracking Service | Client-facing live streams and tracking projections | Tracking/read-model data |
| Payment Service | Payment state and signed webhook verification | Payment records and webhook receipts |
| Support Service | Grounded operational support tools and responses | Support metadata, if needed |

Each service owns its data. Other services must not read or write its database directly. Cross-service data is obtained through service APIs or events.

## Communication

- Use synchronous HTTP for queries or commands that need an immediate response.
- Use an event broker for asynchronous facts such as OrderPlaced, RiderLocationUpdated, OfferAccepted, and OrderStatusChanged.
- Publish events only after the owning service commits its state. Use a transactional outbox where needed to avoid database/message-broker dual-write loss.
- Consumers must be idempotent because messages can be delivered more than once.
- Define event schemas and version them deliberately.

## Data and consistency

- Start with PostgreSQL, with a separate database (or isolated database ownership boundary) per service.
- Never use cross-service database joins.
- Use Redis only for short-lived coordination, caching, and rate limiting where justified; it is not the durable source of truth.
- Cross-service workflows are eventually consistent. Use explicit workflow states, timeouts, retries, and compensating actions rather than assuming a distributed transaction.

## Reliability and observability

- Set request timeouts and bounded retries; do not retry non-idempotent operations blindly.
- Propagate correlation/trace IDs across service calls and events.
- Record structured logs and service-level health/readiness checks.
- Design for duplicate messages, delayed events, unavailable dependencies, and partial failures.

## Dispatch invariants

1. Only eligible riders (online, fresh location, capacity, compatible status) can receive offers.
2. An expired offer cannot be accepted.
3. An order has at most one active rider assignment.
4. A rider cannot accept an offer for an ineligible order.
5. Assignment decisions are explainable and benchmarked against a nearest-eligible-rider baseline.

## Initial implementation strategy

The existing FastAPI application and its 17 passing tests are the starting point for the Order Service, not a finished microservices system. Next, extract it into a dedicated service with its own configuration, API contract, tests, and container. Then introduce the remaining services incrementally and validate communication and failure behaviour locally before deployment.

## Open decisions

- Event broker choice and local development setup.
- Whether the gateway is a dedicated service or a lightweight edge configuration initially.
- Exact event schemas and versioning policy.
- Dispatch workflow orchestration and compensation rules.
- Per-service database provisioning and migration strategy.
