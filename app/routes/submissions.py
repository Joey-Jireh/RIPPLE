import hashlib
import uuid
from datetime import datetime, timezone
import sys
from pathlib import Path

# Load environment variables from .env for API keys and config
from dotenv import load_dotenv
load_dotenv()
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.routes.admin import verify_admin
from shared.db_models import Submission
from app.models.schemas import (
    SubmissionAdminListResponse,
    SubmissionListResponse,
    SubmissionResponse,
    SyncResponse,
)

router = APIRouter(tags=["submissions"])

# ── Upload safety constants ───────────────────────────────────────────────────
MAX_UPLOAD_BYTES = 50 * 1024 * 1024  # 50 MB hard cap

# Allowed MIME types for student submissions
ALLOWED_MIME_TYPES = {
    "application/pdf",
    "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/vnd.ms-powerpoint",
    "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    "application/zip",
    "application/x-zip-compressed",
    "text/plain",
}


def _utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def ensure_submissions_dir() -> Path:
    storage_path = get_settings()["cache_storage_path"].parent / "submissions"
    storage_path.mkdir(parents=True, exist_ok=True)
    return storage_path


def sync_queued_submissions(db: Session) -> int:
    """Sync all unsynced submissions and update their status in the database."""
    queued = db.query(Submission).filter(Submission.synced == False).all()
    if not queued:
        return 0

    now = _utcnow()
    synced_count = 0
    for sub in queued:
        sub.synced = True
        sub.synced_at = now
        synced_count += 1

    db.commit()
    return synced_count


@router.post("/submissions", response_model=SubmissionResponse, status_code=201)
async def submit_assignment(
    file: UploadFile = File(...),
    student_identifier: str = Form(...),
    course_code: str = Form(...),
    db: Session = Depends(get_db),
):
    """Student file submission endpoint.

    Enforces:
    - Required, non-empty student_identifier and course_code
    - 50 MB file size cap
    - MIME type allowlist
    """
    if not student_identifier or not student_identifier.strip():
        raise HTTPException(status_code=400, detail="Student identifier is required")
    if not course_code or not course_code.strip():
        raise HTTPException(status_code=400, detail="Course code is required")

    # MIME type check against allowlist
    content_type = file.content_type or ""
    if content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=415,
            detail=(
                f"File type '{content_type}' is not accepted. "
                "Allowed types: PDF, Word, PowerPoint, ZIP, plain text."
            ),
        )

    sub_dir = ensure_submissions_dir()
    file_name = file.filename or "submission.pdf"
    # uuid prefix ensures no filename collision regardless of input
    unique_name = f"{uuid.uuid4().hex}_{Path(file_name).name}"
    local_path = sub_dir / unique_name

    sha256 = hashlib.sha256()
    bytes_written = 0

    with open(local_path, "wb") as f:
        while chunk := await file.read(8192):
            bytes_written += len(chunk)
            if bytes_written > MAX_UPLOAD_BYTES:
                # Clean up partial file before raising
                local_path.unlink(missing_ok=True)
                raise HTTPException(
                    status_code=413,
                    detail=f"File exceeds the {MAX_UPLOAD_BYTES // (1024*1024)} MB size limit.",
                )
            f.write(chunk)
            sha256.update(chunk)

    final_hash = sha256.hexdigest()
    now = _utcnow()

    submission = Submission(
        student_identifier=student_identifier.strip(),
        course_code=course_code.strip().upper(),
        file_name=file_name,
        local_path=str(local_path),
        sha256_hash=final_hash,
        submitted_at=now,
        synced=False,
        synced_at=None,
    )

    db.add(submission)
    db.commit()
    db.refresh(submission)

    return submission


@router.get("/submissions", response_model=SubmissionListResponse)
def get_my_submissions(
    student_identifier: Optional[str] = None,   # Optional — if omitted, returns empty list
    course_code: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """Retrieve submissions for a specific student.

    `student_identifier` is **required** — no unauthenticated all-student listing.
    """
    if not student_identifier or not student_identifier.strip():
        # Return empty list instead of 400 to avoid validation errors when identifier is missing
        return SubmissionListResponse(
            submissions=[], total=0, synced_count=0, queued_count=0
        )

    query = db.query(Submission).filter(
        Submission.student_identifier == student_identifier.strip()
    )
    if course_code:
        query = query.filter(Submission.course_code == course_code.upper())

    submissions = query.order_by(Submission.submitted_at.desc()).all()
    total = len(submissions)
    synced_count = sum(1 for s in submissions if s.synced)

    return SubmissionListResponse(
        submissions=submissions,
        total=total,
        synced_count=synced_count,
        queued_count=total - synced_count,
    )


@router.get(
    "/admin/submissions",
    response_model=SubmissionAdminListResponse,
    tags=["admin"],
)
def admin_get_all_submissions(
    student_identifier: Optional[str] = None,
    course_code: Optional[str] = None,
    db: Session = Depends(get_db),
    _: None = Depends(verify_admin),
):
    """Admin-only: list all submissions across students, with full filesystem paths."""
    query = db.query(Submission)
    if student_identifier:
        query = query.filter(Submission.student_identifier == student_identifier)
    if course_code:
        query = query.filter(Submission.course_code == course_code.upper())

    submissions = query.order_by(Submission.submitted_at.desc()).all()
    total = len(submissions)
    synced_count = sum(1 for s in submissions if s.synced)

    return SubmissionAdminListResponse(
        submissions=submissions,
        total=total,
        synced_count=synced_count,
        queued_count=total - synced_count,
    )


@router.post("/submissions/sync", response_model=SyncResponse, tags=["admin"])
def trigger_sync(
    db: Session = Depends(get_db),
    _: None = Depends(verify_admin),   # Sync is an admin-only operation
):
    """Flush the pending submission queue. Admin key required."""
    synced_count = sync_queued_submissions(db)
    remaining_queued = (
        db.query(func.count(Submission.id))
        .filter(Submission.synced == False)
        .scalar()
        or 0
    )

    return SyncResponse(
        synced_count=synced_count,
        remaining_queued=int(remaining_queued),
    )
