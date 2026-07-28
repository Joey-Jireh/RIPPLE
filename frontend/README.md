# RIPPLE Frontend

Student and admin dashboards for **RIPPLE — Replicated Intelligent Peer-to-Peer Local Exchange**.
Group 1, Department of Computer Science, KNUST · 2025/2026.

This repository covers the **Week 1–4** frontend deliverables from the project timeline. It is built against the team's API contract (v1), not against anyone's unfinished backend — ground rule #1.

## Quick start

```bash
npm install
npm run dev
```

Open the printed URL (default `http://localhost:5173`). The app starts in **mock mode**: every screen works immediately with realistic sample data, no backend needed. `npm run build` produces the production bundle in `dist/`.

## The Week 4 integration checkpoint

When Teammate 3's node is ready, edit **`src/config.js`** — nothing else:

1. `USE_MOCK: false`
2. `API_BASE_URL: "http://<ripple-node-ip>/api/v1"`
3. `ADMIN_KEY: "<the shared secret>"`

Every API call in the app goes through `src/api/index.js`, which picks the mock or the real implementation based on that flag, so no component code changes at integration.

> CORS note for Teammate 3: while the frontend dev server (port 5173) and the API are on different origins, the backend needs CORS enabled (FastAPI `CORSMiddleware`). In production, serving the built `dist/` folder from the same FastAPI node removes the problem entirely.

## What is built, by week

| Week | Deliverable | Where |
| --- | --- | --- |
| 1 | Project scaffold, config, API client + error handling, mock data matching the contract, formatters | `src/config.js`, `src/api/`, `src/utils/format.js` |
| 2 | Layout and component structure, routing, reusable components | `src/App.jsx`, `src/components/` |
| 3 | File browser with search, dept/course filters, pagination; file detail + download | `src/pages/Browse.jsx`, `src/pages/FileDetail.jsx` |
| 4 | Admin skeleton: overview stats, file management (fetch/evict), health page | `src/pages/admin/` |

Weeks 5–6 (AI assistant, recommendations, Recharts analytics) have visible placeholders in the UI and stub notes in `src/api/realApi.js`.

## Project structure

```
src/
├── config.js            One place for base URL, admin key, mock switch
├── api/
│   ├── client.js        fetch wrapper: query params, X-Admin-Key, error shape
│   ├── realApi.js       1:1 functions for each contract endpoint
│   ├── mockApi.js       Same functions answered locally (Weeks 1–3)
│   ├── mockData.js      Sample data using the contract's exact field names
│   └── index.js         Exports mock or real based on CONFIG.USE_MOCK
├── hooks/useApi.js      Loading / error / reload for every page
├── utils/format.js      formatBytes, formatDate, formatUptime, fileKind…
├── components/          TopBar, FileCard, SearchBar, filters, badges, states
└── pages/
    ├── Browse.jsx       /            student file browser
    ├── FileDetail.jsx   /files/:id   metadata + download
    └── admin/           /admin, /admin/files, /admin/health
```

## Endpoints consumed (API contract v1)

Student (no auth): `GET /files`, `GET /files/{id}`, `GET /files/{id}/download`.
Admin (`X-Admin-Key` header): `GET /admin/stats`, `POST /admin/fetch`, `DELETE /admin/files/{id}`, plus `GET /health`.

Two contract notes the team should settle before Week 5:

- **No total count on lists.** `GET /files` returns `{ files: [...] }` with no total, so pagination shows Previous/Next instead of numbered pages (Next is enabled when a full page comes back). Adding a `total` field to the contract would allow proper page numbers.
- **`POST /files/{id}/ask` is undefined.** The ground rules name it as a student-facing endpoint but no request/response shape exists in the contract. Agree one (e.g. `{ question }` → `{ answer }`) with Teammates 1 and 3 before the Week 5 assistant build.

## Design notes

Fonts (Sora) are bundled through npm rather than loaded from a CDN because RIPPLE serves clients on an **internet-free network** — external font/CDN requests would hang forever on real deployments. For the same reason, keep all future assets local.
