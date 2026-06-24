# RIPPLE — Frontend & Product (Teammate 2)

React student dashboard and admin panel.

## Setup

```bash
npm install
cp .env.example .env
npm run dev
```

## Key Files

| File | Purpose |
|------|---------|
| `src/api/ripple.js` | All API calls — import from here, never call axios directly elsewhere |
| `src/hooks/useFiles.js` | Data hook for file list with filters |
| `src/hooks/useAdminStats.js` | Polling hook for admin stats and heatmap |
| `src/utils/formatBytes.js` | Human-readable file size formatter |
| `src/pages/StudentDashboard.jsx` | Student-facing page (captive portal entry) |
| `src/pages/AdminDashboard.jsx` | Admin analytics page |
| `src/components/student/` | FileBrowser, FileCard, SearchBar, Recommendations |
| `src/components/admin/` | BandwidthCounter, CacheStatus, AccessHeatmap, CrawlerLog |

## Environment Variables

```
VITE_API_URL=http://<ripple-node-ip>:8000/api/v1
VITE_ADMIN_KEY=your_admin_secret
```
