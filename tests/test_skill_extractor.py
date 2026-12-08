from pathlib import Path

import pytest
import spacy

from app.services.job_validator import validate_job_description
from app.services.pdf_parser import extract_pdf_pages
from app.services.skill_extractor import SkillExtractor
from app.services.text_cleaner import clean_resume_pages


SAMPLES = Path(__file__).resolve().parents[1] / "samples"


@pytest.fixture(scope="module")
def extractor():
    return SkillExtractor(spacy.load("en_core_web_sm"))


def test_aliases_case_and_duplicates(extractor):
    assert extractor.extract("JS, JavaScript, js; ML") == [
        "JavaScript", "Machine learning"
    ]


def test_punctuation_heavy_skills(extractor):
    assert extractor.extract("Tools: C++/C#/.NET/Node.js.") == [
        ".NET", "C#", "C++", "Node.js"
    ]


def test_multiword_and_plural_aliases(extractor):
    result = extractor.extract("Active listening, unit test, unit tests.")
    assert result == ["Active listening", "Unit testing"]


def test_substrings_are_not_skills(extractor):
    assert extractor.extract("GitHub and JavaScript") == ["GitHub", "JavaScript"]
    assert extractor.extract("pythonic workflows") == []


def test_overlapping_skills_preserve_separate_mentions(extractor):
    assert extractor.extract("Docker Compose") == ["Docker Compose"]
    assert extractor.extract("Docker Compose and Docker") == ["Docker", "Docker Compose"]


def test_slash_inside_catalog_skill(extractor):
    assert extractor.extract("Experience with TCP/IP.") == ["TCP/IP"]


def test_sample_resume_and_job(extractor):
    pages = extract_pdf_pages((SAMPLES / "fake_resume.pdf").read_bytes())
    resume = clean_resume_pages(pages)
    job = validate_job_description(
        (SAMPLES / "sample_job_description.txt").read_text(encoding="utf-8")
    )

    resume_skills = set(extractor.extract(resume.cleaned_text))
    job_skills = set(extractor.extract(job))

    assert {"Python", "SQL", "Git", "C++", "C#", ".NET", "Node.js"} <= resume_skills
    assert {"Python", "SQL"} <= resume_skills & job_skills
    assert "Docker" in job_skills - resume_skills
