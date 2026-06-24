from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel
import os

router = APIRouter(tags=["admin"])

def verify_admin(x_admin_key: str = Header(...)):
    if x_admin_key != os.getenv("ADMIN_SECRET_KEY"):
        raise HTTPException(status_code=403, detail="Invalid admin key")

class FetchRequest(BaseModel):
    url: str
    dept: str
    course_code: str

@router.post("/admin/fetch")
async def manual_fetch(body: FetchRequest, x_admin_key: str = Header(...)):
    verify_admin(x_admin_key)
    # TODO: fetch URL, store file, compute SHA-256, return metadata
    pass

@router.delete("/admin/files/{file_id}")
async def evict_file(file_id: int, x_admin_key: str = Header(...)):
    verify_admin(x_admin_key)
    # TODO: delete from disk and DB
    pass

@router.get("/admin/stats")
async def get_stats(x_admin_key: str = Header(...)):
    verify_admin(x_admin_key)
    # TODO: return bandwidth_saved, cache utilization, top files
    pass

@router.get("/admin/stats/heatmap")
async def get_heatmap(x_admin_key: str = Header(...)):
    verify_admin(x_admin_key)
    # TODO: return 7x24 access count matrix
    pass

@router.get("/admin/stats/ml")
async def get_ml_accuracy(x_admin_key: str = Header(...)):
    verify_admin(x_admin_key)
    # TODO: return ML accuracy log over time
    pass

@router.get("/admin/crawler/log")
async def get_crawler_log(limit: int = 50, x_admin_key: str = Header(...)):
    verify_admin(x_admin_key)
    # TODO: return crawler activity log
    pass

@router.get("/crawler/sources")
async def list_sources(x_admin_key: str = Header(...)):
    verify_admin(x_admin_key)
    pass

@router.post("/crawler/sources")
async def add_source(x_admin_key: str = Header(...)):
    verify_admin(x_admin_key)
    pass

@router.post("/crawler/run")
async def run_crawler(x_admin_key: str = Header(...)):
    verify_admin(x_admin_key)
    pass

@router.get("/prefetch/queue")
async def get_prefetch_queue(x_admin_key: str = Header(...)):
    verify_admin(x_admin_key)
    pass
