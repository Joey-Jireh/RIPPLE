import uuid
import pytest
from fastapi.testclient import TestClient
from app.main import app

# Initialize FastAPI test client
client = TestClient(app)

def test_health_check():
    """Verify system health endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "scheduler_active" in data

def test_crawler_sources_flow():
    """Verify creating and listing departmental crawler sources."""
    # Generate a unique URL for each test execution to avoid SQLite UNIQUE constraint collisions
    unique_test_url = f"https://example.com/dept-source-{uuid.uuid4()}.md"
    payload = {
        "url": unique_test_url,
        "dept": "CS"
    }
    
    # 1. Register a new source
    post_res = client.post("/api/v1/crawler/sources", json=payload)
    assert post_res.status_code == 200
    source_data = post_res.json()
    assert source_data["dept"] == "CS"
    assert source_data["status"] == "active"

    # 2. Retrieve sources list
    get_res = client.get("/api/v1/crawler/sources")
    assert get_res.status_code == 200
    sources_list = get_res.json().get("sources", [])
    assert len(sources_list) > 0

def test_prefetch_queue():
    """Verify pre-fetch candidate queue retrieval."""
    response = client.get("/api/v1/prefetch/queue")
    assert response.status_code == 200
    data = response.json()
    assert "queue" in data
    assert isinstance(data["queue"], list)

def test_recommendations_endpoint():
    """Verify recommendation engine endpoint returns expected structure."""
    response = client.get("/api/v1/files/1/recommendations?limit=3")
    assert response.status_code == 200
    data = response.json()
    assert "recommendations" in data
    assert len(data["recommendations"]) <= 3