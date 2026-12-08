from pathlib import Path
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from app.main import app


SAMPLES = Path(__file__).resolve().parents[1] / "samples"


@pytest.fixture(scope="module")
def client():
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("RESUMEMATCH_MODE", "lightweight")
        with TestClient(app) as test_client:
            yield test_client


def test_multipart_upload_returns_verified_score(client):
    pdf = (SAMPLES / "fake_resume.pdf").read_bytes()
    job = (SAMPLES / "sample_job_description.txt").read_text(encoding="utf-8")
    response = client.post(
        "/api/analyze",
        files={"resume": ("fake_resume.pdf", pdf, "application/pdf")},
        data={"job_description": job},
    )
    assert response.status_code == 200, response.text
    result = response.json()
    assert result["score"] == 39.12
    assert result["mode"] == "lightweight"
    assert result["matched_skills"] == ["Python", "SQL"]
    assert result["section_scores"]["education"] is None
    assert UUID(result["trace_id"]).version == 4
    assert "taylor@example.com" not in response.text


def test_openapi_documents_both_upload_fields(client):
    response = client.get("/openapi.json")
    assert response.status_code == 200
    operation = response.json()["paths"]["/api/analyze"]["post"]
    schema = operation["requestBody"]["content"]["multipart/form-data"]["schema"]
    assert set(schema["required"]) == {"resume", "job_description"}
    assert schema["properties"]["resume"]["format"] == "binary"
