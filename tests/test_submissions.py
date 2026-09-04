import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.database import get_db
from app.db.models import Base, Submission
from app.main import app
from app.routes.submissions import sync_queued_submissions

ADMIN_HEADERS = {"X-Admin-Key": "change-me-before-deployment"}

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(autouse=True)
def setup_db():
    app.dependency_overrides[get_db] = override_get_db
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    db.query(Submission).delete()
    db.commit()
    db.close()
    yield
    app.dependency_overrides.clear()


client = TestClient(app)


def test_submit_assignment_success(tmp_path, monkeypatch):
    monkeypatch.setattr("app.routes.submissions.ensure_submissions_dir", lambda: tmp_path)

    response = client.post(
        "/api/v1/submissions",
        data={"student_identifier": "20876543", "course_code": "CS 352"},
        files={"file": ("test_assignment.pdf", b"Sample PDF Content for Submission", "application/pdf")},
    )

    assert response.status_code == 201
    data = response.json()
    assert data["student_identifier"] == "20876543"
    assert data["course_code"] == "CS 352"
    assert data["file_name"] == "test_assignment.pdf"
    assert "local_path" not in data  # Privacy check: filesystem path must not be leaked to student
    assert data["synced"] is False
    assert len(data["sha256_hash"]) == 64


def test_get_submissions_list(tmp_path, monkeypatch):
    monkeypatch.setattr("app.routes.submissions.ensure_submissions_dir", lambda: tmp_path)

    client.post(
        "/api/v1/submissions",
        data={"student_identifier": "20876543", "course_code": "CS 352"},
        files={"file": ("assignment1.pdf", b"Content 1", "application/pdf")},
    )
    client.post(
        "/api/v1/submissions",
        data={"student_identifier": "20876544", "course_code": "CS 352"},
        files={"file": ("assignment2.pdf", b"Content 2", "application/pdf")},
    )

    # Privacy check: unauthenticated /submissions without student_identifier must 422
    unauth_res = client.get("/api/v1/submissions")
    assert unauth_res.status_code == 422

    # Query specific student history
    response = client.get("/api/v1/submissions?student_identifier=20876543")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["submissions"][0]["student_identifier"] == "20876543"

    # Admin query across all students requires admin key
    admin_res = client.get("/api/v1/admin/submissions", headers=ADMIN_HEADERS)
    assert admin_res.status_code == 200
    assert admin_res.json()["total"] == 2


def test_sync_submissions(tmp_path, monkeypatch):
    monkeypatch.setattr("app.routes.submissions.ensure_submissions_dir", lambda: tmp_path)

    client.post(
        "/api/v1/submissions",
        data={"student_identifier": "20876543", "course_code": "CS 352"},
        files={"file": ("assignment1.pdf", b"Content 1", "application/pdf")},
    )

    # Sync without admin key fails 403
    unauth_sync = client.post("/api/v1/submissions/sync")
    assert unauth_sync.status_code == 403

    # Sync with admin key succeeds 200
    response = client.post("/api/v1/submissions/sync", headers=ADMIN_HEADERS)
    assert response.status_code == 200
    data = response.json()
    assert data["synced_count"] == 1
    assert data["remaining_queued"] == 0

    list_res = client.get("/api/v1/submissions?student_identifier=20876543")
    assert list_res.json()["synced_count"] == 1
    assert list_res.json()["queued_count"] == 0
