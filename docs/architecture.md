# Architecture

## Decision
Tomato Live will use independently deployable microservices to demonstrate service ownership, network boundaries, asynchronous messaging, and failure handling. Keep the service count small and split along meaningful business capabilities.

## Service boundaries

| Service | Responsibility | Data ownership |
|---|---|---|
| API Gateway | Public entry point, routing, cross-cutting request controls | No business data |
| Order Service | Order creation, idempotency, lifecycle | Orders and order history |
| Rider Service | Rider profiles, availability, location ingestion | Rider state and latest locations |
| Dispatch Service | Candidate selection, scoring, offers, assignment | Offers and assignment decisions |
| Tracking Service | Live streams and tracking projections | Tracking/read-model data |
| Payment Service | Payment state and signed webhook verification | Payments and webhook receipts |
| Support Service | Grounded operational support | Support metadata, if needed |

Each service owns its data. Other services must not access its database directly. Cross-service data comes through APIs or events.

## Communication
- Synchronous HTTP for queries or commands needing an immediate response.
- An event broker for asynchronous facts such as OrderPlaced, RiderLocationUpdated, OfferAccepted, and OrderStatusChanged.
- Publish events only after the owning service commits state. Use a transactional outbox where needed to avoid database/message-broker dual-write loss.
- Consumers must be idempotent because messages may be delivered more than once.
- Define and version event schemas deliberately.

## Data and consistency
- PostgreSQL with a separate database or strict ownership boundary per service.
- No cross-service database joins.
- Redis only for justified short-lived coordination, caching, and rate limiting; never the durable source of truth.
- Cross-service workflows are eventually consistent. Use explicit workflow states, timeouts, retries, and compensating actions rather than distributed transactions.

## Reliability and observability
- Set request timeouts and bounded retries; do not blindly retry non-idempotent operations.
- Propagate correlation/trace IDs across calls and events.
- Use structured logs and service-level health/readiness checks.
- Design for duplicate messages, delayed events, unavailable dependencies, and partial failures.

## Dispatch invariants
1. Only eligible riders (online, fresh location, capacity, compatible status) receive offers.
2. Expired offers cannot be accepted.
3. An order has at most one active rider assignment.
4. A rider cannot accept an offer for an ineligible order.
5. Assignment decisions are explainable and benchmarked against a nearest-eligible-rider baseline.

## Implementation strategy
The existing FastAPI application and its 17 passing tests are the starting point for the Order Service, not a finished microservices system. Extract it into a dedicated service with its own configuration, API contract, tests, and container. Add other services incrementally and validate communication and failure behaviour locally before deployment.

## Open decisions
- Event broker choice and local development setup.
- Whether the gateway is a dedicated service or lightweight edge configuration initially.
- Event schemas and versioning policy.
- Dispatch workflow orchestration and compensation rules.
- Per-service database provisioning and migrations.
