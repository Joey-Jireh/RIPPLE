import time

from fastapi import APIRouter

from app.core.cache_engine import check_storage_ok
from app.core.database import check_db_connection
from app.models.schemas import HealthResponse

router = APIRouter(tags=["health"])

_START_TIME = time.monotonic()


@router.get("/health", response_model=HealthResponse)
def health_check():
    db_ok = check_db_connection()
    storage_ok = check_storage_ok()
    scheduler_ok = True  # Wired when crawler scheduler is integrated

    status = "ok" if db_ok and storage_ok else "degraded"
    return HealthResponse(
        status=status,
        storage_ok=storage_ok,
        db_ok=db_ok,
        scheduler_ok=scheduler_ok,
        uptime_seconds=int(time.monotonic() - _START_TIME),
    )
