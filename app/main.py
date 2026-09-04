import sys
from pathlib import Path

from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

# Ensure repository root is in sys.path so `shared` and `app` are importable
repo_root = Path(__file__).resolve().parent.parent
if str(repo_root) not in sys.path:
    sys.path.insert(0, str(repo_root))

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.db.database import engine, SessionLocal
from app.db.models import Base
from app.routers import ai  # Only the AI assistant router remains from intelligence layer
from app.crawler.service import run_crawler_cycle

# All API routes — crawler/prefetch/recommendations served through protected admin & files routes
from app.routes import admin, files, submissions, health as network_health
from app.routes.submissions import sync_queued_submissions, ensure_submissions_dir
from app.core.cache_engine import ensure_cache_dir

# Create database tables on startup
Base.metadata.create_all(bind=engine)

# Single shared scheduler instance — exposed so health endpoint can read .running
scheduler = AsyncIOScheduler()


async def scheduled_crawler_job():
    """Run the intelligence crawler cycle every 60 s in the background."""
    db = SessionLocal()
    try:
        await run_crawler_cycle(db)
    finally:
        db.close()


async def scheduled_submission_sync_job():
    """Flush offline submission queue every 30 s when network is reachable."""
    db = SessionLocal()
    try:
        sync_queued_submissions(db)
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_cache_dir()
    ensure_submissions_dir()
    global scheduler
    try:
        if scheduler.running:
            scheduler.shutdown(wait=False)
    except Exception:
        pass
    scheduler = AsyncIOScheduler()
    scheduler.add_job(scheduled_crawler_job, "interval", seconds=60)
    scheduler.add_job(scheduled_submission_sync_job, "interval", seconds=30)
    scheduler.start()
    yield
    try:
        if scheduler.running:
            scheduler.shutdown(wait=False)
    except Exception:
        pass


app = FastAPI(title="RIPPLE Unified API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    # Wildcard is fine for the captive-portal LAN; lock down in production
    allow_origins=["*"],
    allow_credentials=False,   # credentials require an explicit origin list, not "*"
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Route registration order matters: more-specific paths first ──────────────
# AI assistant (intelligence layer)
app.include_router(ai.router, prefix="/api/v1")

# Core file & download routes (includes authenticated /files/{id}/recommendations)
app.include_router(files.router, prefix="/api/v1")

# Student assignment submissions
app.include_router(submissions.router, prefix="/api/v1")

# Admin panel: stats, fetch, evict, crawler sources, prefetch queue (all X-Admin-Key gated)
app.include_router(admin.router, prefix="/api/v1")

# Health check (accessible at both /health and /api/v1/health)
app.include_router(network_health.router)
app.include_router(network_health.router, prefix="/api/v1")

# ── Captive portal detection endpoints (M1) ───────────────────────────────────
# These are the URLs that Android, iOS, and Windows use to detect captive portals.
# Responding correctly causes the OS to auto-open the browser to the portal page.

@app.get("/generate_204", include_in_schema=False)
def android_probe():
    """Android CNA probe — redirecting signals a captive portal network and opens browser window."""
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/", status_code=302)


@app.get("/hotspot-detect.html", include_in_schema=False)
def apple_probe():
    """Apple CNA probe — redirecting triggers Apple Captive Network Assistant popup."""
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/", status_code=302)


@app.get("/connecttest.txt", include_in_schema=False)
def windows_probe():
    """Windows NCSI probe — redirecting triggers Windows Network Login prompt."""
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/", status_code=302)


@app.get("/redirect", include_in_schema=False)
def windows_redirect():
    """Windows NCSI redirect target."""
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/")


# ── Frontend SPA static files (C4) ───────────────────────────────────────────
# Mount the built React app so the captive portal serves the dashboard directly.
_dist_dir = repo_root / "frontend" / "dist"
if _dist_dir.exists():
    # Serve /assets/* and other static resources
    app.mount("/assets", StaticFiles(directory=str(_dist_dir / "assets")), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def spa_fallback(full_path: str):
        """SPA catch-all: serve index.html for any non-API path so React Router works."""
        index = _dist_dir / "index.html"
        return FileResponse(str(index))
