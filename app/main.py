import sys
import os
from pathlib import Path

# Ensure repository root is in sys.path
repo_root = Path(__file__).resolve().parent.parent
if str(repo_root) not in sys.path:
    sys.path.insert(0, str(repo_root))


from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.db.database import engine, SessionLocal
from app.db.models import Base
from app.routers import crawler, prefetch, recommendations
from app.crawler.service import run_crawler_cycle

# Network layer routes
from app.routes import admin, files, health as network_health
from app.core.cache_engine import ensure_cache_dir

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize background scheduler
scheduler = AsyncIOScheduler()

async def scheduled_crawler_job():
    """Background task that runs the crawler cycle periodically."""
    db = SessionLocal()
    try:
        await run_crawler_cycle(db)
    finally:
        db.close()

@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_cache_dir()
    scheduler.add_job(scheduled_crawler_job, "interval", seconds=60)
    scheduler.start()
    yield
    scheduler.shutdown()

app = FastAPI(title="RIPPLE Unified API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register intelligence routes (take priority for recommendations/crawler/prefetch)
app.include_router(recommendations.router, prefix="/api/v1")
app.include_router(crawler.router, prefix="/api/v1")
app.include_router(prefetch.router, prefix="/api/v1")

# Register network routes
app.include_router(files.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")
app.include_router(network_health.router, prefix="/api/v1")

@app.get("/health")
def health_check():
    return {"status": "ok", "scheduler_active": scheduler.running}