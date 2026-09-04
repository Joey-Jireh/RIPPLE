from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class FileSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    dept: Optional[str] = None
    course_code: Optional[str] = None
    file_size: int
    content_type: Optional[str] = None
    access_count: int = 0
    fetch_date: Optional[datetime] = None
    is_pinned: bool = False


class FileDetail(FileSummary):
    original_url: str
    sha256_hash: str
    last_accessed: Optional[datetime] = None


class FileListResponse(BaseModel):
    files: list[FileSummary]


class FetchRequest(BaseModel):
    url: str
    dept: str
    course_code: str


class FetchResponse(BaseModel):
    file_id: int
    sha256_hash: str
    file_size: int
    status: Literal["cached", "already_exists"]


class DeleteResponse(BaseModel):
    deleted: bool


class RecommendationItem(BaseModel):
    id: int
    name: str
    dept: Optional[str] = None
    course_code: Optional[str] = None
    file_size: int
    score: float


class RecommendationsResponse(BaseModel):
    recommendations: list[RecommendationItem]


class TopFile(BaseModel):
    id: int
    name: str
    access_count: int


class AdminStatsResponse(BaseModel):
    bandwidth_saved_bytes: int
    downloads_count: int = 0
    cache_used_bytes: int
    cache_limit_bytes: int
    total_files: int
    top_files: list[TopFile]
    total_submissions: int = 0
    synced_submissions: int = 0
    queued_submissions: int = 0


class HeatmapResponse(BaseModel):
    heatmap: list[list[int]]


class MlAccuracyEntry(BaseModel):
    week: int
    accuracy: float


class MlStatsResponse(BaseModel):
    accuracy_log: list[MlAccuracyEntry]


class CrawlerLogEntry(BaseModel):
    run_at: datetime
    new_files: int
    updated_files: int
    status: str


class CrawlerLogResponse(BaseModel):
    log: list[CrawlerLogEntry]


class CrawlerSource(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    url: str
    dept: Optional[str] = None
    last_crawled: Optional[datetime] = None
    status: str


class CrawlerSourceListResponse(BaseModel):
    sources: list[CrawlerSource]


class CrawlerSourceCreate(BaseModel):
    url: str
    dept: str


class CrawlerSourceCreateResponse(BaseModel):
    id: int
    url: str
    dept: str
    status: str = "active"


class CrawlerRunResponse(BaseModel):
    queued: int
    updated: int
    run_at: datetime


class PrefetchQueueItem(BaseModel):
    file_id: int
    reason: Literal["heuristic", "ml"]
    scheduled_at: datetime


class PrefetchQueueResponse(BaseModel):
    queue: list[PrefetchQueueItem]


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    storage_ok: bool
    db_ok: bool
    scheduler_ok: bool
    uptime_seconds: int


class SubmissionResponse(BaseModel):
    """Student-safe response — no filesystem paths exposed."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    student_identifier: str
    course_code: str
    file_name: str
    sha256_hash: str
    submitted_at: datetime
    synced: bool
    synced_at: Optional[datetime] = None


class SubmissionAdminResponse(SubmissionResponse):
    """Admin-only response that additionally exposes the local filesystem path."""
    local_path: str


class SubmissionListResponse(BaseModel):
    submissions: list[SubmissionResponse]
    total: int
    synced_count: int
    queued_count: int


class SubmissionAdminListResponse(BaseModel):
    submissions: list[SubmissionAdminResponse]
    total: int
    synced_count: int
    queued_count: int


class SyncResponse(BaseModel):
    synced_count: int
    remaining_queued: int


class AIQueryRequest(BaseModel):
    prompt: str
    course_code: Optional[str] = None
    file_id: Optional[int] = None
    mode: Literal["qa", "summary", "practice"] = "qa"


class AIQueryResponse(BaseModel):
    answer: str
    sources: list[str] = Field(default_factory=list)
    generated_at: datetime

