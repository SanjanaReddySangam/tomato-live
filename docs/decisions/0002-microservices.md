# ADR 0002: Adopt independently deployable microservices

- **Status:** Accepted
- **Date:** 2026-12-29
- **Supersedes:** ADR 0001 (modular monolith)

## Context

Tomato Live is designed to demonstrate distributed-systems engineering through independent service ownership, explicit network contracts, asynchronous events, resilience, and observable failure handling. A modular monolith would be simpler to operate, but the target system requires independently deployable business capabilities and distributed communication.

## Decision

Adopt a small microservices architecture with boundaries around orders, riders, dispatch, tracking, payments, and operational support, fronted by an API gateway. Each service owns its data and exposes versioned APIs and/or events. Use synchronous HTTP only where an immediate result is needed and asynchronous messaging for decoupled workflows.

The existing FastAPI code remains a tested starting point for the Order Service. Services will be extracted incrementally; the repository must not claim that the full architecture is implemented until each service is independently runnable and tested.

## Consequences

- Services can be developed, tested, and deployed independently.
- Each service owns its data; cross-service joins and shared-table coupling are prohibited.
- Network failures, timeouts, retries, duplicate messages, eventual consistency, and observability become first-class concerns.
- Local development and deployment are more complex and require container orchestration and a message broker.
- The initial service count will remain limited, with each boundary justified by a distinct business capability.
- Distributed transactions will be avoided; workflows will use explicit states and compensating actions where necessary.
```