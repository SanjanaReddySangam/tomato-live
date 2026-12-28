# Tomato Live

**An intelligent food-delivery dispatch and real-time tracking platform.**

Tomato Live is an engineering portfolio project exploring the backend systems behind a food-delivery workflow: order state transitions, rider availability, dispatch decisions, real-time tracking, payment event verification, and operational support.

> **Project status:** Early development. Features are implemented incrementally; the documentation distinguishes planned capabilities from verified behavior.

## Why this project?

A delivery platform is more than a collection of CRUD endpoints. It must coordinate multiple actors whose actions can happen concurrently and whose network connections can fail. Tomato Live is designed as a practical study in:

- Correct state transitions and idempotent APIs.
- Concurrency-safe rider assignment and expiring offers.
- Location freshness and rider availability.
- Event-driven updates and Server-Sent Events (SSE).
- Payment webhook authenticity and replay protection.
- Explainable dispatch decisions and measurable optimization.
- Grounded AI-assisted operational support.

## Planned capabilities

| Area | Intended behavior | Status |
|---|---|---|
| API foundation | FastAPI application, health endpoint, interactive docs | Implemented (initial) |
| Order lifecycle | Create orders and validate state transitions | Planned |
| Rider presence | Record location and detect stale/offline riders | Planned |
| Dispatch | Rank eligible riders and issue time-limited offers | Planned |
| Assignment safety | Prevent double assignment under concurrent requests | Planned |
| Live tracking | Stream order updates to clients using SSE | Planned |
| Payments | Verify signed webhook events | Planned |
| Support assistant | Answer from application state through controlled tools | Planned |
| Simulation | Exercise dispatch with synthetic riders and orders | Planned |
| Observability | Capture useful logs and benchmark results | Planned |

## Architecture direction

The initial design uses a modular FastAPI application with PostgreSQL as the durable source of truth. Redis is intended for short-lived coordination and caching; background jobs handle work that should not block request processing. The dispatch engine remains a separately testable domain module.

    Clients / Simulator
            |
            v
        FastAPI API
            |
            +------ Order & Rider domain services
            |                 |
            |                 v
            |             PostgreSQL
            |
            +------ Dispatch engine ------ Redis
            |
            +------ Event publisher ------ SSE clients
            |
            +------ Background workers
            |
            +------ Support tools / optional local LLM

This is an evolving design, not a claim that every component is already implemented. See [docs/architecture.md](docs/architecture.md) for the current decisions and open questions.

## Technology choices

- **Python + FastAPI** — typed HTTP APIs and asynchronous request handling.
- **PostgreSQL** — durable relational data and transactional invariants.
- **Redis** — short-lived state, coordination, and caching where justified.
- **ARQ** — asynchronous background jobs.
- **Server-Sent Events** — one-way live updates from server to client.
- **Pytest + HTTPX** — unit and API-level tests.
- **Railway** — deployment target.

The stack may be adjusted when implementation evidence shows a better trade-off.

## Getting started

Requires Python 3.11 or newer.

```powershell
# Clone the repository
git clone https://github.com/SanjanaReddySangam/tomato-live.git
cd tomato-live

# Create and activate a virtual environment (Windows PowerShell)
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install the project and development tools
python -m pip install -e ".[dev]"

# Run the API
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs for the interactive API documentation and http://127.0.0.1:8000/health for the health endpoint.

Run automated checks:

```powershell
pytest
ruff check .
```

The initial API is intentionally small. Database, Redis, and worker services will be introduced in later milestones with their own setup instructions.

## Engineering principles

1. **Correctness before cleverness.** State invariants and failure cases come before optimization.
2. **Database constraints are part of the design.** Application checks alone are not enough for concurrency-sensitive rules.
3. **Measure improvements.** Dispatch changes must be compared against a clearly defined baseline.
4. **Keep AI grounded.** The support assistant should use explicit application tools and should not invent order facts.
5. **Document what is true.** Planned, implemented, tested, and deployed features are labelled separately.

## Development roadmap

1. Repository foundation and runnable API.
2. Order domain and lifecycle validation.
3. Rider presence and location freshness.
4. Dispatch scoring, offers, and safe acceptance.
5. Real-time order tracking.
6. Payment webhook verification and reliability tests.
7. Grounded support assistant.
8. Load simulation, benchmarks, and deployment.

Track the next implementation milestone in [Issue #1](https://github.com/SanjanaReddySangam/tomato-live/issues/1).

## Learning notes

This project is also a structured learning exercise. Concepts, trade-offs, and interview explanations will be documented alongside the code so that design decisions can be explained and defended.

## License

A license will be selected before the project is presented as an open-source reusable codebase.
