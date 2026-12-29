# Tomato Live

**An intelligent food-delivery dispatch and real-time tracking platform.**

Tomato Live is an engineering portfolio project exploring the backend systems behind a food-delivery workflow: order state transitions, rider availability, dispatch decisions, real-time tracking, payment event verification, and operational support.

> **Project status:** Early development. The current code is a tested API foundation and order-domain starting point. The planned microservices are not all implemented yet.

## Why this project?

A delivery platform must coordinate multiple actors whose actions can happen concurrently and whose network connections can fail. Tomato Live is designed to study:

- Correct state transitions and idempotent APIs.
- Concurrency-safe rider assignment and expiring offers.
- Location freshness and rider availability.
- Event-driven updates and Server-Sent Events (SSE).
- Payment webhook authenticity and replay protection.
- Explainable dispatch decisions and measurable optimization.
- Grounded AI-assisted operational support.
- Distributed-systems reliability across independently deployable services.

## Architecture

Tomato Live follows a microservices architecture. An API gateway fronts a small set of business-capability services:

| Service | Responsibility | Status |
|---|---|---|
| API Gateway | Public routing and cross-cutting request controls | Planned |
| Order Service | Order creation, idempotency and lifecycle | Foundation exists; extraction pending |
| Rider Service | Rider availability and location | Planned |
| Dispatch Service | Rider ranking, offers and assignment | Planned |
| Tracking Service | Live tracking streams and read models | Planned |
| Payment Service | Payment state and signed webhooks | Planned |
| Support Service | Grounded operational support | Planned |

Services own their data. They communicate through synchronous HTTP when an immediate response is needed and asynchronous events for decoupled workflows. PostgreSQL provides durable storage per service; Redis is reserved for justified short-lived coordination and caching. An event broker, idempotent consumers, transactional outbox, timeouts, retries, and correlation IDs will be introduced as the services are implemented.

See [the architecture document](docs/architecture.md) and [ADR 0002](docs/decisions/0002-microservices.md) for the design decision and trade-offs.

## Technology direction

- **Python + FastAPI** — service APIs.
- **PostgreSQL** — service-owned durable data.
- **Redis** — short-lived coordination and caching where justified.
- **Message broker** — asynchronous domain events (selection pending).
- **Docker** — repeatable service environments.
- **Server-Sent Events** — one-way live updates.
- **Pytest + HTTPX** — automated tests.
- **Railway** — deployment target.

Technology choices will be validated during implementation rather than treated as completed infrastructure.

## Current local setup

Requires Python 3.11 or newer. The current starter API runs from the repository root:

```powershell
git clone https://github.com/SanjanaReddySangam/tomato-live.git
cd tomato-live
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m pytest -v
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs for interactive API documentation and http://127.0.0.1:8000/health for the health endpoint.

## Engineering principles

1. Correctness before cleverness.
2. Every service owns its data; no shared-database shortcuts.
3. Design for duplicate messages and partial failures.
4. Measure dispatch improvements against a defined baseline.
5. Keep AI grounded in explicit application tools.
6. Distinguish planned, implemented, tested, and deployed capabilities.

## Development roadmap

1. Repository foundation and order lifecycle tests.
2. Extract the Order Service as an independently runnable service.
3. Define service contracts and domain event schemas.
4. Add Rider and Dispatch services with safe offer acceptance.
5. Add message-driven workflows and failure handling.
6. Add Tracking and Payment services.
7. Add grounded Support service.
8. Build load simulation, benchmarks, observability, and deployment.

## Learning notes

This project is also a structured learning exercise. Concepts, trade-offs, and interview explanations will be documented alongside the code so design decisions can be explained and defended.
