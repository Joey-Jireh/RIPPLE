from datetime import datetime, timedelta, timezone
from pathlib import Path

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.config import get_settings
from shared.db_models import File


def _utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def get_cache_used_bytes(db: Session) -> int:
    used = db.query(func.coalesce(func.sum(File.file_size), 0)).scalar()
    return int(used or 0)


def expire_stale_files(db: Session) -> int:
    """Remove files past TTL unless pinned. Returns count evicted."""
    now = _utcnow()
    stale = (
        db.query(File)
        .filter(File.is_pinned.is_(False))
        .filter(File.ttl_expiry.isnot(None))
        .filter(File.ttl_expiry < now)
        .all()
    )
    count = 0
    for file in stale:
        _delete_file_record(file, db)
        count += 1
    if count:
        db.commit()
    return count


def evict_to_limit(db: Session) -> int:
    """LRU eviction when cache exceeds CACHE_MAX_BYTES. Skips pinned files."""
    settings = get_settings()
    max_bytes = settings["cache_max_bytes"]
    evicted = 0

    while get_cache_used_bytes(db) > max_bytes:
        victim = (
            db.query(File)
            .filter(File.is_pinned.is_(False))
            .order_by(File.last_accessed.asc().nullsfirst(), File.fetch_date.asc())
            .first()
        )
        if not victim:
            break
        _delete_file_record(victim, db)
        evicted += 1

    if evicted:
        db.commit()
    return evicted


def maybe_pin_popular(db: Session, file: File) -> None:
    threshold = get_settings()["popularity_pin_threshold"]
    if file.access_count >= threshold:
        file.is_pinned = True


def _delete_file_record(file: File, db: Session) -> None:
    path = Path(file.local_path)
    if path.exists():
        path.unlink()
    db.delete(file)


def delete_file(db: Session, file_id: int) -> bool:
    file = db.query(File).filter(File.id == file_id).first()
    if not file:
        return False
    _delete_file_record(file, db)
    db.commit()
    return True
