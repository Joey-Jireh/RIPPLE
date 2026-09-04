"""
Shared SQLAlchemy models — used by both network/ and intelligence/.
Import from here to keep schema in one place.
"""
from sqlalchemy import Column, Integer, String, BigInteger, Boolean, DateTime, Float, ForeignKey
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class File(Base):
    __tablename__ = "files"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    original_url = Column(String, nullable=False, unique=True)
    local_path = Column(String, nullable=False)
    sha256_hash = Column(String(64), nullable=False)
    file_size = Column(BigInteger, nullable=False)  # bytes
    content_type = Column(String)
    dept = Column(String)
    course_code = Column(String)
    fetch_date = Column(DateTime)
    last_accessed = Column(DateTime)
    access_count = Column(Integer, default=0)
    ttl_expiry = Column(DateTime)
    is_pinned = Column(Boolean, default=False)

class AccessLog(Base):
    __tablename__ = "access_logs"
    id = Column(Integer, primary_key=True)
    file_id = Column(Integer, ForeignKey("files.id"), nullable=False)
    accessed_at = Column(DateTime, nullable=False)
    day_of_week = Column(Integer)   # 0=Mon, 6=Sun
    hour_of_day = Column(Integer)   # 0-23
    week_of_semester = Column(Integer)

class CrawlerSource(Base):
    __tablename__ = "crawler_sources"
    id = Column(Integer, primary_key=True)
    url = Column(String, nullable=False, unique=True)
    dept = Column(String)
    last_crawled = Column(DateTime)
    status = Column(String, default="active")  # active | error | paused

class BandwidthSaving(Base):
    __tablename__ = "bandwidth_savings"
    id = Column(Integer, primary_key=True)
    file_id = Column(Integer, ForeignKey("files.id"), nullable=False)
    file_size = Column(BigInteger, nullable=False)
    served_at = Column(DateTime, nullable=False)

class Submission(Base):
    __tablename__ = "submissions"
    id = Column(Integer, primary_key=True)
    student_identifier = Column(String, nullable=False)
    course_code = Column(String, nullable=False)
    file_name = Column(String, nullable=False)
    local_path = Column(String, nullable=False)
    sha256_hash = Column(String(64), nullable=False)
    submitted_at = Column(DateTime, nullable=False)
    synced = Column(Boolean, default=False)
    synced_at = Column(DateTime, nullable=True)

