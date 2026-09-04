import pytest
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import app

client = TestClient(app)


def test_settings_expose_gemini_configuration():
    settings = get_settings()
    assert "gemini_api_key" in settings
    assert "gemini_model" in settings


def test_ai_query_qa_mode():
    response = client.post(
        "/api/v1/ai/query",
        json={"prompt": "Explain peer to peer caching", "course_code": "CS 352", "mode": "qa"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
    assert "generated_at" in data


def test_ai_query_summary_mode():
    response = client.post(
        "/api/v1/ai/query",
        json={"prompt": "Summarize caching techniques", "course_code": "CS 352", "mode": "summary"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "Summary" in data["answer"] or "caching" in data["answer"].lower()


def test_ai_query_practice_mode():
    response = client.post(
        "/api/v1/ai/query",
        json={"prompt": "Generate questions for CS 352", "course_code": "CS 352", "mode": "practice"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "Practice" in data["answer"] or "Q1" in data["answer"]
