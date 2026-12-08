from pathlib import Path
from uuid import uuid4

import pytest
import spacy

from app.services import analysis
from app.services.job_validator import JobInputError
from app.services.pdf_parser import PDFInputError
from app.services.skill_extractor import SkillExtractor


SAMPLES = Path(__file__).resolve().parents[1] / "samples"
JOB = (SAMPLES / "sample_job_description.txt").read_text(encoding="utf-8")


def test_sample_response_matches_verified_result():
    trace_id = uuid4()
    result = analysis.analyze_submission(
        (SAMPLES / "fake_resume.pdf").read_bytes(),
        JOB,
        trace_id,
        "lightweight",
        SkillExtractor(spacy.blank("en")),
    )

    assert result.score == 39.12
    assert result.trace_id == trace_id
    assert result.scored_at.utcoffset().total_seconds() == 0
    assert result.matched_skills == ["Python", "SQL"]
    assert set(result.missing_skills) == {"Data quality", "Docker"}
    assert result.section_scores.education is None
    assert result.components.semantic.status == "disabled"
    assert any(s.priority == "High" and "Docker" in s.action for s in result.suggestions)

    body = result.model_dump_json()
    assert "taylor@example.com" not in body
    assert "Taylor Sample" not in body
    assert JOB.strip() not in body


def test_invalid_job_stops_before_pdf_parsing(monkeypatch):
    def unexpected_parse(_):
        pytest.fail("PDF parser ran before job validation")

    monkeypatch.setattr(analysis, "extract_pdf_pages", unexpected_parse)
    with pytest.raises(JobInputError) as error:
        analysis.analyze_submission(b"", "SQL", uuid4(), "lightweight", None)
    assert error.value.code == "job_too_short"


def test_invalid_pdf_returns_safe_parser_error():
    with pytest.raises(PDFInputError) as error:
        analysis.analyze_submission(
            b"FAKE_PRIVATE_MARKER", JOB, uuid4(), "lightweight", None
        )
    assert error.value.code == "invalid_file_type"
    assert "FAKE_PRIVATE_MARKER" not in str(error.value)


def test_page_labels_only_stop_before_scoring(monkeypatch):
    monkeypatch.setattr(analysis, "extract_pdf_pages", lambda _: ["Page 1 of 1"])
    with pytest.raises(PDFInputError) as error:
        analysis.analyze_submission(b"", JOB, uuid4(), "lightweight", None)
    assert error.value.code == "no_readable_text"
