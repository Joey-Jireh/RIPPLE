from fastapi import APIRouter, Depends, Header
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models import CrawlerSource
from app.crawler.service import run_crawler_cycle

router = APIRouter(tags=["Crawler"])

class SourceCreate(BaseModel):
    url: str
    dept: str

@router.get("/crawler/sources")
def list_crawler_sources(db: Session = Depends(get_db)):
    """Matches API Contract: GET /crawler/sources[cite: 2]"""
    sources = db.query(CrawlerSource).all()
    return {
        "sources": [
            {
                "id": s.id,
                "url": s.url,
                "dept": s.dept,
                "last_crawled": s.last_crawled.isoformat() if s.last_crawled else None,
                "status": s.status
            }
            for s in sources
        ]
    }

@router.post("/crawler/sources")
def register_crawler_source(payload: SourceCreate, db: Session = Depends(get_db)):
    """Matches API Contract: POST /crawler/sources[cite: 2]"""
    source = CrawlerSource(url=payload.url, dept=payload.dept, status="active")
    db.add(source)
    db.commit()
    db.refresh(source)
    
    return {
        "id": source.id,
        "url": source.url,
        "dept": source.dept,
        "status": source.status
    }

@router.post("/crawler/run")
async def trigger_crawler_run(x_admin_key: Optional[str] = Header(None), db: Session = Depends(get_db)):
    """Matches API Contract: POST /crawler/run[cite: 2]"""
    summary = await run_crawler_cycle(db)
    return summary