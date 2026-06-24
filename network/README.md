# RIPPLE — Network & Backend (Teammate 3)

FastAPI server, caching engine, captive portal, DNS redirection.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # fill in values
uvicorn app.main:app --reload --port 8000
```

## Key Files

| File | Purpose |
|------|---------|
| `app/main.py` | FastAPI app entry point, router registration |
| `app/routes/files.py` | `/files` and `/files/{id}/*` endpoints |
| `app/routes/admin.py` | `/admin/*` and `/crawler/*` endpoints |
| `app/routes/health.py` | `/health` endpoint |
| `app/core/cache_engine.py` | Fetch, store, stream logic |
| `app/core/eviction.py` | LRU + TTL eviction policy |
| `app/core/integrity.py` | SHA-256 file verification |
| `app/core/database.py` | SQLAlchemy session and connection |
| `app/models/schemas.py` | Pydantic request/response models |

## Running Tests

```bash
pytest tests/
```
