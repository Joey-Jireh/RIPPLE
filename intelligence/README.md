# RIPPLE — Intelligence & Data Engineering (Teammate 1)

Content crawler, ML pre-fetcher, and recommendation engine.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Running the Crawler Scheduler

```bash
python -m crawler.scheduler
```

## Generating Synthetic Training Data

```bash
python -m prefetch.synthetic_data
```

## Key Files

| File | Purpose |
|------|---------|
| `crawler/scheduler.py` | APScheduler — runs crawler on interval |
| `crawler/source_monitor.py` | Visits source URLs, detects new/updated files |
| `crawler/hash_checker.py` | SHA-256 comparison for remote files |
| `prefetch/heuristic.py` | Popularity-threshold pre-fetch rule |
| `prefetch/ml_model.py` | RandomForest classifier for demand spike prediction |
| `prefetch/synthetic_data.py` | Generates synthetic access logs for initial training |
| `recommender/collaborative_filter.py` | Item-based co-occurrence similarity model |
| `recommender/api.py` | Internal FastAPI endpoint consumed by backend |

## Running Tests

```bash
pytest tests/
```
