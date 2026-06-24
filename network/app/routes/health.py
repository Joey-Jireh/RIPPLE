from fastapi import APIRouter

router = APIRouter(tags=["health"])

@router.get("/health")
async def health_check():
    # TODO: check DB connection, storage availability, scheduler status
    return {
        "status": "ok",
        "storage_ok": True,
        "db_ok": True,
        "scheduler_ok": True,
        "uptime_seconds": 0
    }
