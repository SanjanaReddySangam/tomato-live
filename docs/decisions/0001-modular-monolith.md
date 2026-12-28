# ADR 0001: Start with a modular monolith

- **Status:** Accepted
- **Date:** 2026-12-28

## Context

The project has several related domains—orders, riders, dispatch, payments, and tracking—but no demonstrated need for independently deployed services. Splitting them now would add network, deployment, and debugging complexity before core invariants are understood.

## Decision

Build a modular monolith using FastAPI. Keep domain logic in Python modules that do not depend on HTTP request objects. Use PostgreSQL transactions for durable state and introduce Redis/background workers only when a concrete requirement needs them.

## Consequences

- Easier local setup and end-to-end testing.
- Clear module boundaries preserve future extraction options.
- A single deployment is a scaling limit, but it is appropriate for the initial workload and learning goals.
- Domain boundaries and database ownership must remain explicit to avoid a monolith becoming tightly coupled.
