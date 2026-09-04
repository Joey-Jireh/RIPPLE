import hmac

from fastapi import APIRouter, Depends, Header, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.cache_engine import fetch_and_cache, get_access_heatmap, get_admin_stats
from app.core.config import get_settings
from app.core.database import get_db
from app.core.eviction import delete_file
from app.models.schemas import (
    AdminStatsResponse,
    CrawlerLogResponse,
    CrawlerRunResponse,
    CrawlerSourceCreate,
    CrawlerSourceCreateResponse,
    CrawlerSourceListResponse,
    DeleteResponse,
    FetchRequest,
    FetchResponse,
    HeatmapResponse,
    MlStatsResponse,
    PrefetchQueueResponse,
)
from shared.db_models import CrawlerSource

router = APIRouter(tags=["admin"])


def verify_admin(x_admin_key: str = Header(None, alias="X-Admin-Key")):
    """Reject requests with missing or wrong admin key.

    Uses hmac.compare_digest to prevent timing-based key enumeration.
    Always returns 403 (not 422) so callers cannot distinguish 'missing' from 'wrong'.
    """
    expected = get_settings()["admin_secret_key"]
    if not x_admin_key or not hmac.compare_digest(x_admin_key, expected):
        raise HTTPException(status_code=403, detail="Invalid or missing admin key")



@router.post("/admin/fetch", response_model=FetchResponse)
def manual_fetch(
    body: FetchRequest,
    db: Session = Depends(get_db),
    _: None = Depends(verify_admin),
):
    file, status = fetch_and_cache(db, body.url, body.dept, body.course_code)
    return FetchResponse(
        file_id=file.id,
        sha256_hash=file.sha256_hash,
        file_size=file.file_size,
        status=status,
    )


@router.delete("/admin/files/{file_id}", response_model=DeleteResponse)
def evict_file(
    file_id: int,
    db: Session = Depends(get_db),
    _: None = Depends(verify_admin),
):
    if not delete_file(db, file_id):
        raise HTTPException(status_code=404, detail="File not found")
    return DeleteResponse(deleted=True)


@router.get("/admin/stats", response_model=AdminStatsResponse)
def get_stats(db: Session = Depends(get_db), _: None = Depends(verify_admin)):
    return AdminStatsResponse(**get_admin_stats(db))


@router.get("/admin/stats/heatmap", response_model=HeatmapResponse)
def get_heatmap(db: Session = Depends(get_db), _: None = Depends(verify_admin)):
    return HeatmapResponse(heatmap=get_access_heatmap(db))


@router.get("/admin/stats/ml", response_model=MlStatsResponse)
def get_ml_accuracy(_: None = Depends(verify_admin)):
    # Populated by intelligence module once ML training runs
    return MlStatsResponse(accuracy_log=[])


@router.get("/admin/crawler/log", response_model=CrawlerLogResponse)
def get_crawler_log(
    limit: int = Query(default=50, ge=1, le=200),
    _: None = Depends(verify_admin),
):
    # No crawler_runs table yet — intelligence will populate this later
    return CrawlerLogResponse(log=[])


@router.get("/crawler/sources", response_model=CrawlerSourceListResponse)
def list_sources(db: Session = Depends(get_db), _: None = Depends(verify_admin)):
    sources = db.query(CrawlerSource).order_by(CrawlerSource.id.asc()).all()
    return CrawlerSourceListResponse(sources=sources)


@router.post("/crawler/sources", response_model=CrawlerSourceCreateResponse)
def add_source(
    body: CrawlerSourceCreate,
    db: Session = Depends(get_db),
    _: None = Depends(verify_admin),
):
    existing = db.query(CrawlerSource).filter(CrawlerSource.url == body.url).first()
    if existing:
        return CrawlerSourceCreateResponse(
            id=existing.id,
            url=existing.url,
            dept=existing.dept,
            status=existing.status,
        )

    source = CrawlerSource(url=body.url, dept=body.dept, status="active")
    db.add(source)
    db.commit()
    db.refresh(source)
    return CrawlerSourceCreateResponse(
        id=source.id,
        url=source.url,
        dept=source.dept,
        status=source.status,
    )


@router.post("/crawler/run", response_model=CrawlerRunResponse)
def run_crawler(_: None = Depends(verify_admin)):
    # Triggered by intelligence scheduler in production
    from datetime import datetime, timezone

    return CrawlerRunResponse(
        queued=0,
        updated=0,
        run_at=datetime.now(timezone.utc),
    )


@router.get("/prefetch/queue", response_model=PrefetchQueueResponse)
def get_prefetch_queue(_: None = Depends(verify_admin)):
    # Populated by intelligence prefetch module
    return PrefetchQueueResponse(queue=[])
