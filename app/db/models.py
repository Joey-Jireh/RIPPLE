from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class CrawlerSource(Base):
    """
    Departmental URLs registered for automatic scraping[cite: 1, 2].
    """
    __tablename__ = "crawler_sources"

    id = Column(Integer, primary_key=True, index=True)
    url = Column(String, nullable=False, unique=True)
    dept = Column(String, nullable=False, index=True)
    last_crawled = Column(DateTime(timezone=True), nullable=True)
    status = Column(String, default="active", nullable=False) # 'active' | 'error' | 'paused'


class AccessLog(Base):
    """
    Tracks every file download to power pre-fetching and recommendations[cite: 1, 2].
    """
    __tablename__ = "access_logs"

    id = Column(Integer, primary_key=True, index=True)
    file_id = Column(Integer, ForeignKey("files.id"), nullable=False, index=True)
    accessed_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    day_of_week = Column(Integer, nullable=False) # 0 = Monday, 6 = Sunday
    hour_of_day = Column(Integer, nullable=False) # 0 - 23
    week_of_semester = Column(Integer, nullable=False)


class File(Base):
    """
    File metadata table shared with backend teammate.
    """
    __tablename__ = "files"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    original_url = Column(String, nullable=False)
    local_path = Column(String, nullable=False)
    dept = Column(String, nullable=False)
    course_code = Column(String, nullable=False)
    file_size = Column(Integer, nullable=False)
    content_type = Column(String, nullable=False)
    sha256_hash = Column(String, nullable=False)
    fetch_date = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    last_accessed = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    access_count = Column(Integer, default=0)
    ttl_expiry = Column(DateTime(timezone=True), nullable=True)
    is_pinned = Column(Boolean, default=False)