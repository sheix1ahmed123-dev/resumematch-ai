from pathlib import Path

import pytest
import spacy

from app.services.job_validator import validate_job_description
from app.services.pdf_parser import extract_pdf_pages
from app.services.skill_extractor import SkillExtractor
from app.services.suggestions import build_suggestions
from app.services.text_cleaner import clean_resume_pages


@pytest.fixture(scope="module")
def extractor():
    return SkillExtractor(spacy.blank("en"))


def test_sample_priorities_and_evidence(extractor):
    samples = Path(__file__).resolve().parents[1] / "samples"
    resume = clean_resume_pages(extract_pdf_pages((samples / "fake_resume.pdf").read_bytes()))
    job = validate_job_description((samples / "sample_job_description.txt").read_text(encoding="utf-8"))
    missing = set(extractor.extract(job)) - set(extractor.extract(resume.cleaned_text))
    items = build_suggestions(resume.cleaned_text, job, missing, extractor)

    assert items[0]["priority"] == "High" and "Docker" in items[0]["action"]
    assert any(i["priority"] == "Medium" and "Data quality" in i["action"] for i in items)
    assert not any("contact method" in i["action"] for i in items)
    assert not any("truthful measure" in i["action"] for i in items)


def test_optional_skill_is_not_high_priority(extractor):
    items = build_suggestions("Skills: Python", "Docker is not required.", ["Docker"], extractor)
    assert not any(i["priority"] == "High" for i in items)


def test_date_range_is_neither_contact_nor_achievement(extractor):
    text = "Experience\n2020-2024\nWorked on internal reporting."
    items = build_suggestions(text, "", [], extractor)
    actions = [i["action"] for i in items]
    assert any("contact method" in a for a in actions)
    assert any("truthful measure" in a for a in actions)
    assert any("specific action" in a for a in actions)


def test_counts_percentage_as_evidence(extractor):
    items = build_suggestions("Projects\nReduced delays by 20%.", "", [], extractor)
    assert not any("truthful measure" in i["action"] for i in items)


def test_missing_headings_and_length(extractor):
    items = build_suggestions("Skills: Python", "", [], extractor)
    assert any("education section" in i["action"] for i in items)
    assert not any("skills section" in i["action"] for i in items)
    assert any("below" in i["reason"] for i in items)


def test_long_resume_suggestion(extractor):
    items = build_suggestions("reporting " * 1201, "", [], extractor)
    assert any("above" in i["reason"] for i in items)
