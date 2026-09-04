import hashlib
import httpx
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.db.models import CrawlerSource, File

async def stream_and_hash_url(url: str):
    """
    Streams content from a URL in chunks to compute SHA-256 without loading huge files into RAM.
    Returns SHA-256 hash string, content type, and total size in bytes[cite: 1, 2].
    """
    sha256 = hashlib.sha256()
    total_bytes = 0
    content_type = "application/octet-stream"

    async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
        try:
            async with client.stream("GET", url) as response:
                if response.status_code != 200:
                    return {"success": False, "error": f"HTTP {response.status_code}"}
                
                content_type = response.headers.get("Content-Type", "application/octet-stream")
                
                # Stream in 64KB chunks to compute SHA-256 efficiently[cite: 1]
                async for chunk in response.aiter_bytes(chunk_size=65536):
                    sha256.update(chunk)
                    total_bytes += len(chunk)
            
            # Extract clean filename from URL path
            filename = url.split("/")[-1].split("?")[0] or "unnamed_resource"

            return {
                "success": True,
                "filename": filename,
                "sha256_hash": sha256.hexdigest(),
                "file_size": total_bytes,
                "content_type": content_type
            }
        except Exception as e:
            return {"success": False, "error": str(e)}


from app.core.cache_engine import fetch_and_cache


async def run_crawler_cycle(db: Session):
    """
    Scans active sources, fetches and caches new/updated files physically on disk.
    """
    sources = db.query(CrawlerSource).filter(CrawlerSource.status == "active").all()
    queued_count = 0
    updated_count = 0

    for source in sources:
        try:
            source.last_crawled = datetime.now(timezone.utc)
            file_obj, status = fetch_and_cache(
                db=db,
                url=source.url,
                dept=source.dept or "CS",
                course_code=f"{source.dept or 'CS'}101",
            )
            if status == "cached":
                queued_count += 1
            source.status = "active"
        except Exception as e:
            source.status = f"error: {str(e)[:50]}"

    db.commit()
    return {
        "sources_checked": len(sources),
        "queued": queued_count,
        "updated": updated_count,
        "run_at": datetime.now(timezone.utc).isoformat(),
    }