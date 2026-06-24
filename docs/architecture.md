# RIPPLE — Architecture Overview

## System Layers

```
[Student Device]
      │ connects to RIPPLE hotspot (hostapd)
      ▼
[dnsmasq] — intercepts DNS, assigns IP via DHCP
      │ redirects HTTP probe → captive portal
      ▼
[FastAPI Server — network/]
      │ serves cached files at full local speed
      │ fetches uncached files from internet (once)
      │ logs every access to access_logs
      ▼
[PostgreSQL DB — shared/]
      │
      ├── [Crawler — intelligence/crawler/]
      │       monitors source URLs nightly
      │       detects new/updated files via SHA-256
      │
      ├── [Pre-Fetcher — intelligence/prefetch/]
      │       heuristic: popularity threshold
      │       ML: RandomForest demand spike prediction
      │
      └── [Recommender — intelligence/recommender/]
              item-based collaborative filtering
              exposed via /files/{id}/recommendations
```

## Data Flow

1. Student connects → captive portal opens RIPPLE dashboard
2. Student requests file → backend checks cache
   - HIT: stream from local disk, log bandwidth saving
   - MISS: fetch from internet, store, stream, log
3. Nightly: crawler checks sources, queues new files
4. Pre-fetcher runs during off-peak hours (midnight–6am)
5. Recommender reads access_logs, updates co-occurrence matrix
