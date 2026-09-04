import uuid
import pytest
from fastapi.testclient import TestClient
from app.main import app

ADMIN_HEADERS = {"X-Admin-Key": "change-me-before-deployment"}


def test_health_check():
    """Verify system health endpoint."""
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["scheduler_ok"] is True
        assert "uptime_seconds" in data


def test_crawler_sources_flow():
    """Verify creating and listing departmental crawler sources (requires admin key)."""
    with TestClient(app) as client:
        # Unauthenticated request must fail
        unauth_res = client.get("/api/v1/crawler/sources")
        assert unauth_res.status_code == 403

        # Authenticated request
        unique_test_url = f"https://example.com/dept-source-{uuid.uuid4()}.md"
        payload = {
            "url": unique_test_url,
            "dept": "CS"
        }
        
        post_res = client.post("/api/v1/crawler/sources", json=payload, headers=ADMIN_HEADERS)
        assert post_res.status_code == 200
        source_data = post_res.json()
        assert source_data["dept"] == "CS"

        get_res = client.get("/api/v1/crawler/sources", headers=ADMIN_HEADERS)
        assert get_res.status_code == 200
        sources_list = get_res.json().get("sources", [])
        assert len(sources_list) > 0


def test_prefetch_queue():
    """Verify pre-fetch candidate queue retrieval (requires admin key)."""
    with TestClient(app) as client:
        unauth_res = client.get("/api/v1/prefetch/queue")
        assert unauth_res.status_code == 403

        response = client.get("/api/v1/prefetch/queue", headers=ADMIN_HEADERS)
        assert response.status_code == 200
        data = response.json()
        assert "queue" in data
        assert isinstance(data["queue"], list)


def test_recommendations_endpoint():
    """Verify recommendation engine endpoint returns expected structure."""
    with TestClient(app) as client:
        response = client.get("/api/v1/files/1/recommendations?limit=3")
        assert response.status_code == 200
        data = response.json()
        assert "recommendations" in data
        assert len(data["recommendations"]) <= 3