# ADR 0001: Start with a modular monolith

- **Status:** Superseded by ADR 0002
- **Date:** 2026-12-28

## Context

The project initially had several related domains—orders, riders, dispatch, payments, and tracking—but no demonstrated need for independently deployed services. Splitting them at that stage would have added network, deployment, and debugging complexity before core invariants were understood.

## Original decision

Build a modular monolith using FastAPI. Keep domain logic in Python modules that do not depend on HTTP request objects. Use PostgreSQL transactions for durable state and introduce Redis/background workers only when a concrete requirement needs them.

## Outcome

The architecture direction was subsequently revised. ADR 0002 adopts independently deployable microservices, with incremental extraction from the existing FastAPI foundation. This record is retained as the history of the original architectural decision.
```