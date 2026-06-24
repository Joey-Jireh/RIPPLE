# RIPPLE — Replicated Intelligent Peer-to-Peer Local Exchange

An autonomous, internet-free campus content delivery and distribution system.

**Group 1 · Department of Computer Science, KNUST · 2025/2026**

---

## Repository Structure

```
ripple/
├── network/        # Teammate 3 — Backend, caching engine, captive portal, FastAPI server
├── intelligence/   # Teammate 1 — Crawler, ML pre-fetcher, recommendation engine
├── frontend/       # Teammate 2 — React student dashboard and admin panel
├── shared/         # Shared DB models and constants used across teammates
└── docs/           # Architecture diagrams, DB schema, API contract
```

## How to Run (Full System)

Each component has its own README with setup instructions. Start in this order:

1. Database: `cd shared && psql -f db_schema.sql`
2. Backend: `cd network && uvicorn app.main:app --reload`
3. Intelligence: `cd intelligence && python -m crawler.scheduler`
4. Frontend: `cd frontend && npm run dev`

## Team

| Role | Teammate | Directory |
|------|----------|-----------|
| Network & Backend | Teammate 3 | `network/` |
| Intelligence & Data | Teammate 1 | `intelligence/` |
| Frontend & Product | Teammate 2 | `frontend/` |

## API Contract

See `docs/api_contract.md`. All teammates build against this — not against each other's code.

## Base URL (local)

```
http://<ripple-node-ip>/api/v1
```
