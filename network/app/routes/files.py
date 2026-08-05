import httpx
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.cache_engine import (
    build_download_response,
    fetch_and_cache,
    get_file,
    list_files,
)
from app.core.config import get_settings
from app.core.database import get_db
from shared.db_models import File
from app.models.schemas import (
    FileDetail,
    FileListResponse,
    RecommendationItem,
    RecommendationsResponse,
)

router = APIRouter(tags=["files"])


@router.get("/files", response_model=FileListResponse)
def list_cached_files(
    dept: str | None = None,
    course: str | None = None,
    q: str | None = None,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    files = list_files(db, dept=dept, course=course, q=q, limit=limit, offset=offset)
    return FileListResponse(files=files)


@router.get("/files/{file_id}", response_model=FileDetail)
def get_file_metadata(file_id: int, db: Session = Depends(get_db)):
    file = get_file(db, file_id)
    if not file:
        raise HTTPException(status_code=404, detail="File not found")
    return file


@router.get("/files/{file_id}/download")
def download_file(file_id: int, db: Session = Depends(get_db)):
    return build_download_response(db, file_id)


@router.get("/files/{file_id}/recommendations", response_model=RecommendationsResponse)
async def get_recommendations(
    file_id: int,
    limit: int = Query(default=5, ge=1, le=20),
    db: Session = Depends(get_db),
):
    file = get_file(db, file_id)
    if not file:
        raise HTTPException(status_code=404, detail="File not found")

    settings = get_settings()
    url = f"{settings['intelligence_url']}/internal/recommend/{file_id}"

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(url, params={"limit": limit})
            if response.status_code == 200:
                data = response.json()
                return RecommendationsResponse(
                    recommendations=[RecommendationItem(**item) for item in data.get("recommendations", [])]
                )
    except httpx.HTTPError:
        pass

    # Fallback until intelligence service is running
    related = (
        db.query(File)
        .filter(File.id != file_id)
        .filter(File.course_code == file.course_code)
        .order_by(File.access_count.desc())
        .limit(limit)
        .all()
    )
    return RecommendationsResponse(
        recommendations=[
            RecommendationItem(
                id=f.id,
                name=f.name,
                dept=f.dept,
                course_code=f.course_code,
                file_size=f.file_size,
                score=0.0,
            )
            for f in related
        ]
    )
