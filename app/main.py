from fastapi import FastAPI
from contextlib import asynccontextmanager
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.db.database import engine, SessionLocal
from app.db.models import Base
from app.routers import crawler, prefetch, recommendations
from app.crawler.service import run_crawler_cycle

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
    # Startup: Start background scheduler (runs crawler every 60 seconds for local testing)
    scheduler.add_job(scheduled_crawler_job, "interval", seconds=60)
    scheduler.start()
    yield
    # Shutdown: Stop scheduler gracefully
    scheduler.shutdown()

app = FastAPI(title="RIPPLE Intelligence Engine", version="1.0.0", lifespan=lifespan)

# Register routes under /api/v1
app.include_router(crawler.router, prefix="/api/v1")
app.include_router(prefetch.router, prefix="/api/v1")
app.include_router(recommendations.router, prefix="/api/v1")

@app.get("/health")
def health_check():
    return {"status": "ok", "scheduler_active": scheduler.running}