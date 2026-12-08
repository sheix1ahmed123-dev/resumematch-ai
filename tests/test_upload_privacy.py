import logging
import re
import tempfile
from io import BytesIO
from pathlib import Path
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.analyze_route import MAX_REQUEST_BYTES
from app.config import MAX_PDF_BYTES
from app.main import app


SAMPLES = Path(__file__).resolve().parents[1] / "samples"
PDF = (SAMPLES / "fake_resume.pdf").read_bytes()
JOB = (SAMPLES / "sample_job_description.txt").read_text(encoding="utf-8")
MARKER = "FAKE_PRIVATE_MARKER_7481"


@pytest.fixture(scope="module")
def client():
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("RESUMEMATCH_MODE", "lightweight")
        with TestClient(app) as test_client:
            yield test_client


def post_pdf(client, content, job=JOB, mime="application/pdf"):
    return client.post(
        "/api/analyze",
        files={"resume": (MARKER + ".pdf", content, mime)},
        data={"job_description": job},
    )


def check_error(response, status, code):
    assert response.status_code == status
    payload = response.json()
    assert set(payload) == {"code", "message", "trace_id"}
    assert payload["code"] == code
    assert UUID(payload["trace_id"]).version == 4
    assert MARKER not in response.text


@pytest.mark.parametrize(
    ("content", "mime", "expected_code"),
    [
        (MARKER.encode(), "application/pdf", "invalid_file_type"),
        (PDF, "text/plain", "invalid_file_type"),
    ],
    ids=["pdf-name-with-non-pdf-bytes", "wrong-declared-type"],
)
def test_rejects_wrong_file(client, content, mime, expected_code):
    check_error(post_pdf(client, content, mime=mime), 415, expected_code)


def test_empty_job(client):
    check_error(post_pdf(client, PDF, job=""), 422, "job_too_short")


def test_image_only_pdf(client):
    with BytesIO() as output, Image.new("RGB", (30, 30), "white") as image:
        image.save(output, format="PDF")
        response = post_pdf(client, output.getvalue())
    check_error(response, 422, "no_readable_text")


def test_pdf_one_byte_over_limit(client):
    oversized = PDF.ljust(MAX_PDF_BYTES + 1, b" ")
    check_error(post_pdf(client, oversized), 413, "file_too_large")


def test_request_limit_without_content_length(client):
    def chunks():
        yield b"x" * (MAX_REQUEST_BYTES // 2)
        yield b"x" * (MAX_REQUEST_BYTES // 2 + 1)

    response = client.post(
        "/api/analyze",
        headers={"Content-Type": "multipart/form-data; boundary=fake"},
        content=chunks(),
    )
    assert "content-length" not in response.request.headers
    check_error(response, 413, "request_too_large")


def test_pdf_above_one_mib_stays_in_memory(client, monkeypatch):
    def unexpected_rollover(self):
        pytest.fail("Upload spool attempted to roll over to disk")

    monkeypatch.setattr(tempfile.SpooledTemporaryFile, "rollover", unexpected_rollover)
    # PDF comments before the end-of-file marker keep this synthetic file valid.
    prefix, marker, suffix = PDF.rpartition(b"%%EOF")
    assert marker
    padded = prefix + b"%" + b"x" * (1024 * 1024 + 1) + b"\n" + marker + suffix
    response = post_pdf(client, padded)
    assert response.status_code == 200, response.text


@pytest.mark.parametrize("success", [True, False], ids=["success-log", "error-log"])
def test_request_logs_only_safe_metadata(client, caplog, success):
    caplog.set_level(logging.INFO)
    if success:
        response = post_pdf(client, PDF, job=JOB + " " + MARKER)
        assert response.status_code == 200
        expected_error = "none"
    else:
        response = post_pdf(client, PDF, job=MARKER)
        check_error(response, 422, "job_too_short")
        expected_error = "job_too_short"

    trace_id = response.json()["trace_id"]
    records = [r.getMessage() for r in caplog.records if r.name == "resumematch.requests"]
    assert len(records) == 1
    assert re.fullmatch(
        rf"trace_id={re.escape(trace_id)} duration_ms=\d+\.\d{{2}} "
        rf"status={response.status_code} error_type={expected_error}",
        records[0],
    )
    for private_text in (MARKER, "Taylor Sample", "taylor@example.com", JOB.strip()):
        assert private_text not in caplog.text
        assert private_text not in response.text
