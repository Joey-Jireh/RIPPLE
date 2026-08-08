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


async def run_crawler_cycle(db: Session):
    """
    Scans active sources, computes SHA-256 hashes, and detects new or updated files[cite: 1].
    """
    sources = db.query(CrawlerSource).filter(CrawlerSource.status == "active").all()
    queued_count = 0
    updated_count = 0

    for source in sources:
        result = await stream_and_hash_url(source.url)
        
        if result["success"]:
            # Update source last_crawled timestamp
            source.last_crawled = datetime.now(timezone.utc)
            
            # Check if file already exists in cache index
            existing_file = db.query(File).filter(File.original_url == source.url).first()
            
            if not existing_file:
                # Brand new file discovered -> add entry to files table[cite: 1, 2]
                new_file = File(
                    name=result["filename"],
                    original_url=source.url,
                    local_path=f"/cache/{result['filename']}",
                    dept=source.dept,
                    course_code=f"{source.dept}101", # Default placeholder
                    file_size=result["file_size"],
                    content_type=result["content_type"],
                    sha256_hash=result["sha256_hash"],
                    access_count=0,
                    is_pinned=False
                )
                db.add(new_file)
                queued_count += 1
            elif existing_file.sha256_hash != result["sha256_hash"]:
                # File content modified -> update hash, size, and date[cite: 1, 2]
                existing_file.sha256_hash = result["sha256_hash"]
                existing_file.file_size = result["file_size"]
                existing_file.fetch_date = datetime.now(timezone.utc)
                updated_count += 1

    db.commit()
    return {
        "sources_checked": len(sources),
        "queued": queued_count,
        "updated": updated_count,
        "run_at": datetime.now(timezone.utc).isoformat()
    }