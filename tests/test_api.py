import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.main import app, readiness


@pytest.fixture
def lightweight_client(monkeypatch):
    monkeypatch.setenv("RESUMEMATCH_MODE", "lightweight")
    with TestClient(app) as client:
        yield client


def test_health_over_http(lightweight_client):
    response = lightweight_client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_lightweight_ready_after_startup(lightweight_client):
    response = lightweight_client.get("/api/ready")
    assert response.status_code == 200
    assert response.json() == {
        "mode": "lightweight",
        "ready": True,
        "skills_loaded": True,
        "semantic_loaded": False,
    }


def test_full_mode_requires_semantic_model():
    test_app = FastAPI()
    test_app.add_api_route("/api/ready", readiness, methods=["GET"])
    test_app.state.mode = "full"
    test_app.state.skill_extractor = object()
    test_app.state.semantic_model = None

    with TestClient(test_app) as client:
        response = client.get("/api/ready")

    assert response.status_code == 503
    assert response.json() == {
        "mode": "full",
        "ready": False,
        "skills_loaded": True,
        "semantic_loaded": False,
    }
