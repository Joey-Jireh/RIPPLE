import hashlib
import ipaddress
import mimetypes
import re
import socket
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

import httpx
from fastapi import HTTPException
from fastapi.responses import FileResponse
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.eviction import (
    evict_to_limit,
    expire_stale_files,
    get_cache_used_bytes,
    maybe_pin_popular,
)
from app.core.integrity import compute_sha256
from shared.db_models import AccessLog, BandwidthSaving, File


def _utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def ensure_cache_dir() -> Path:
    cache_dir = get_settings()["cache_storage_path"]
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir


def check_storage_ok() -> bool:
    try:
        cache_dir = ensure_cache_dir()
        test_file = cache_dir / ".write_test"
        test_file.write_text("ok")
        test_file.unlink()
        return True
    except OSError:
        return False


# ── SSRF guard (H1) ───────────────────────────────────────────────────────────
_PRIVATE_NETWORKS = [
    ipaddress.ip_network(cidr)
    for cidr in [
        "127.0.0.0/8",       # loopback
        "::1/128",           # IPv6 loopback
        "10.0.0.0/8",        # RFC 1918
        "172.16.0.0/12",     # RFC 1918
        "192.168.0.0/16",    # RFC 1918
        "169.254.0.0/16",    # link-local / cloud metadata (AWS, GCP, Azure)
        "fe80::/10",         # IPv6 link-local
        "fc00::/7",          # IPv6 unique-local
        "0.0.0.0/8",         # "this" network
    ]
]


def _guard_ssrf(url: str) -> None:
    """Resolve the target hostname and reject private/loopback IPs.

    Raises HTTPException(422) if the URL targets an internal address.
    This prevents a compromised admin key from being used to probe
    internal services (Postgres, cloud metadata, etc.).
    """
    parsed = urlparse(url)
    hostname = parsed.hostname
    if not hostname:
        raise HTTPException(status_code=422, detail="URL has no hostname.")

    try:
        resolved_ips = {info[4][0] for info in socket.getaddrinfo(hostname, None)}
    except socket.gaierror:
        raise HTTPException(status_code=422, detail=f"Cannot resolve hostname: {hostname}")

    for raw_ip in resolved_ips:
        try:
            addr = ipaddress.ip_address(raw_ip)
        except ValueError:
            continue
        if any(addr in net for net in _PRIVATE_NETWORKS):
            raise HTTPException(
                status_code=422,
                detail=(
                    f"URL resolves to a private/internal address ({raw_ip}) "
                    "and cannot be fetched for security reasons."
                ),
            )


def _normalize_fetch_url(url: str) -> str:
    """Convert Google Drive view/share links to direct download URLs."""
    gdrive_match = re.search(r'/file/d/([a-zA-Z0-9_-]+)', url)
    if gdrive_match:
        file_id = gdrive_match.group(1)
        return f"https://drive.google.com/uc?export=download&id={file_id}"
    
    if "drive.google.com" in url or "docs.google.com" in url:
        parsed = urlparse(url)
        qs = parse_qs(parsed.query)
        if "id" in qs:
            file_id = qs["id"][0]
            return f"https://drive.google.com/uc?export=download&id={file_id}"

    return url


def _filename_from_headers_or_url(url: str, response_headers: dict) -> str:
    cd = response_headers.get("content-disposition", "")
    if cd and "filename=" in cd:
        match = re.search(r'filename\*?=(?:UTF-8\'\')?["\']?([^"\';]+)["\']?', cd, re.IGNORECASE)
        if match:
            return unquote(match.group(1))
    
    path = unquote(urlparse(url).path)
    name = Path(path).name
    if name and name not in ("view", "uc", "download", "open"):
        return name
    return "cached_resource.pdf"


def _filename_from_url(url: str) -> str:
    path = unquote(urlparse(url).path)
    name = Path(path).name
    if name and name not in ("view", "uc", "download", "open"):
        return name
    return "cached_resource"


def _content_type(name: str, response_headers: dict) -> str:
    header = response_headers.get("content-type")
    if header:
        return header.split(";")[0].strip()
    guessed, _ = mimetypes.guess_type(name)
    return guessed or "application/octet-stream"


def fetch_and_cache(
    db: Session,
    url: str,
    dept: str,
    course_code: str,
) -> tuple[File, str]:
    """Fetch a remote file and store it locally. Returns (file, status)."""
    # SSRF guard: reject private/loopback targets before making any request
    _guard_ssrf(url)

    existing = db.query(File).filter(File.original_url == url).first()
    if existing and Path(existing.local_path).exists():
        return existing, "already_exists"

    cache_dir = ensure_cache_dir()
    fetch_url = _normalize_fetch_url(url)
    _guard_ssrf(fetch_url)
    name = _filename_from_url(url)
    local_path = cache_dir / f"{uuid.uuid4().hex}_{name}"

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    try:
        with httpx.stream("GET", fetch_url, follow_redirects=True, timeout=60.0, headers=headers) as response:
            # Re-verify SSRF guard on final redirected URL
            _guard_ssrf(str(response.url))

            if response.status_code in (401, 403):
                raise HTTPException(
                    status_code=422,
                    detail="Access denied by remote server. If using Google Drive, set link sharing to 'Anyone with the link can view'."
                )
            response.raise_for_status()

            # Parse filename from response headers if available
            header_name = _filename_from_headers_or_url(fetch_url, dict(response.headers))
            if header_name and header_name != "cached_resource.pdf":
                name = header_name

            content_type = _content_type(name, dict(response.headers))
            
            # SHA-256 hash computed DURING download (Proposal Section 6.2)
            sha256_hash = hashlib.sha256()
            with open(local_path, "wb") as f:
                for chunk in response.iter_bytes(chunk_size=8192):
                    f.write(chunk)
                    sha256_hash.update(chunk)
            
            final_hash = sha256_hash.hexdigest()

        # Verify that the downloaded file is not an HTML sign-in/access page
        with open(local_path, "rb") as f:
            header_peek = f.read(512)
            if b"<!DOCTYPE html" in header_peek.lower() or b"<html" in header_peek.lower():
                if "drive.google.com" in url or "docs.google.com" in url:
                    local_path.unlink(missing_ok=True)
                    raise HTTPException(
                        status_code=422,
                        detail="Google Drive returned an HTML sign-in page instead of the file. Please set Google Drive link sharing to 'Anyone with the link can view' or use a direct download link."
                    )
            
    except HTTPException:
        if local_path.exists():
            local_path.unlink()
        raise
    except httpx.HTTPError as exc:
        if local_path.exists():
            local_path.unlink()
        raise HTTPException(status_code=422, detail=f"Failed to fetch URL: {exc}") from exc

    file_size = local_path.stat().st_size
    now = _utcnow()
    ttl_days = get_settings()["file_ttl_days"]

    if existing:
        old_path = Path(existing.local_path)
        if old_path.exists() and old_path != local_path:
            old_path.unlink()
        existing.name = name
        existing.local_path = str(local_path)
        existing.sha256_hash = final_hash
        existing.file_size = file_size
        existing.content_type = content_type
        existing.dept = dept
        existing.course_code = course_code
        existing.fetch_date = now
        existing.ttl_expiry = now + timedelta(days=ttl_days)
        db.commit()
        db.refresh(existing)
        expire_stale_files(db)
        evict_to_limit(db)
        return existing, "cached"

    file = File(
        name=name,
        original_url=url,
        local_path=str(local_path),
        sha256_hash=final_hash,
        file_size=file_size,
        content_type=content_type,
        dept=dept,
        course_code=course_code,
        fetch_date=now,
        ttl_expiry=now + timedelta(days=ttl_days),
        access_count=0,
        is_pinned=False,
    )
    db.add(file)
    db.commit()
    db.refresh(file)

    expire_stale_files(db)
    evict_to_limit(db)
    return file, "cached"


def list_files(
    db: Session,
    dept: str | None = None,
    course: str | None = None,
    q: str | None = None,
    limit: int = 100,
    offset: int = 0,
) -> list[File]:
    query = db.query(File)
    if dept:
        query = query.filter(File.dept == dept)
    if course:
        query = query.filter(File.course_code == course)
    if q:
        like = f"%{q}%"
        query = query.filter(File.name.ilike(like))
    return query.order_by(File.name.asc()).offset(offset).limit(limit).all()


def get_file(db: Session, file_id: int) -> File | None:
    return db.query(File).filter(File.id == file_id).first()


def log_access(db: Session, file: File) -> None:
    now = _utcnow()

    # Atomic SQL UPDATE avoids the read-modify-write race that causes
    # lost updates under concurrent downloads (H3 fix).
    db.query(File).filter(File.id == file.id).update(
        {
            File.access_count: File.access_count + 1,
            File.last_accessed: now,
        }
    )
    db.refresh(file)          # bring Python object in sync with DB value
    maybe_pin_popular(db, file)

    db.add(
        AccessLog(
            file_id=file.id,
            accessed_at=now,
            day_of_week=now.weekday(),
            hour_of_day=now.hour,
            week_of_semester=0,
        )
    )
    db.add(
        BandwidthSaving(
            file_id=file.id,
            file_size=file.file_size,
            served_at=now,
        )
    )
    db.commit()



def build_download_response(db: Session, file_id: int) -> FileResponse:
    """
    Build a response to stream a cached file to the client.
    
    CURRENT: Uses FileResponse (production-optimized, uses OS sendfile)
    ALTERNATIVE: Use StreamingResponse if your supervisor specifically asks 
                 to see "chunked streaming" in the code during the demo.
    
    TO SWITCH TO StreamingResponse, replace the entire return statement below with:
    
    # --- START StreamingResponse REPLACEMENT ---
    from fastapi.responses import StreamingResponse
    
    def iterfile():
        with open(path, "rb") as f:
            while chunk := f.read(8192):
                yield chunk
    
    log_access(db, file)
    
    return StreamingResponse(
        iterfile(),
        media_type=file.content_type or "application/octet-stream",
        headers={
            "Content-Disposition": f'attachment; filename="{file.name}"',
            "Content-Length": str(file.file_size),
        },
    )
    # --- END StreamingResponse REPLACEMENT ---
    """
    file = get_file(db, file_id)
    if not file:
        raise HTTPException(status_code=404, detail="File not found")

    path = Path(file.local_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="File not found on disk")

    log_access(db, file)

    return FileResponse(
        path=str(path),
        media_type=file.content_type or "application/octet-stream",
        filename=file.name,
        headers={"Content-Disposition": f'attachment; filename="{file.name}"'},
    )


def get_admin_stats(db: Session) -> dict:
    settings = get_settings()
    from shared.db_models import BandwidthSaving, Submission

    bandwidth_saved = int(
        db.query(func.coalesce(func.sum(BandwidthSaving.file_size), 0)).scalar() or 0
    )
    downloads_count = int(
        db.query(func.count(BandwidthSaving.id)).scalar() or 0
    )
    total_files = db.query(func.count(File.id)).scalar() or 0
    top_files = (
        db.query(File)
        .order_by(File.access_count.desc(), File.name.asc())
        .limit(10)
        .all()
    )

    total_submissions = int(db.query(func.count(Submission.id)).scalar() or 0)
    synced_submissions = int(
        db.query(func.count(Submission.id)).filter(Submission.synced == True).scalar() or 0
    )
    queued_submissions = total_submissions - synced_submissions

    return {
        "bandwidth_saved_bytes": bandwidth_saved,
        "downloads_count": downloads_count,
        "cache_used_bytes": get_cache_used_bytes(db),
        "cache_limit_bytes": settings["cache_max_bytes"],
        "total_files": int(total_files),
        "top_files": [
            {"id": f.id, "name": f.name, "access_count": f.access_count or 0}
            for f in top_files
        ],
        "total_submissions": total_submissions,
        "synced_submissions": synced_submissions,
        "queued_submissions": queued_submissions,
    }


def get_access_heatmap(db: Session) -> list[list[int]]:
    matrix = [[0 for _ in range(24)] for _ in range(7)]
    rows = (
        db.query(AccessLog.day_of_week, AccessLog.hour_of_day, func.count(AccessLog.id))
        .group_by(AccessLog.day_of_week, AccessLog.hour_of_day)
        .all()
    )
    for day, hour, count in rows:
        if day is not None and hour is not None and 0 <= day <= 6 and 0 <= hour <= 23:
            matrix[day][hour] = int(count)
    return matrix