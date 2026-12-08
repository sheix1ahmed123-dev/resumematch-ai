import pytest
import spacy

from app.services.match_analysis import analyze_match, degree_labels
from app.services.skill_extractor import SkillExtractor
from app.services.text_cleaner import clean_resume_pages


@pytest.fixture(scope="module")
def extractor():
    return SkillExtractor(spacy.blank("en"))


def test_lightweight_section_scores_and_missing_fields(extractor):
    resume = clean_resume_pages(["Skills: Python\nExperience: Built Python tools."])
    result = analyze_match(resume, "Build tools using Python and Docker.", extractor, "lightweight")

    assert result["matched_skills"] == ["Python"]
    assert result["missing_skills"] == ["Docker"]
    assert result["section_scores"]["skills"] == 50.0
    assert result["section_scores"]["experience_keywords"] > 0
    assert result["section_scores"]["education"] is None
    assert result["components"]["semantic"]["status"] == "disabled"


def test_explicit_education_and_absent_experience(extractor):
    resume = clean_resume_pages(["Education: BSc in Computer Science"])
    result = analyze_match(resume, "Bachelor's degree required.", extractor, "lightweight")
    assert result["section_scores"]["education"] == 100.0
    assert result["section_scores"]["experience_keywords"] is None


def test_no_invented_education_score_for_missing_section(extractor):
    resume = clean_resume_pages(["Skills: Python"])
    result = analyze_match(resume, "Bachelor's degree required.", extractor, "lightweight")
    assert result["section_scores"]["education"] is None


def test_lowercase_ms_is_not_a_degree():
    assert degree_labels("Keep latency below 30 ms.") == set()


def test_full_mode_requires_loaded_model(extractor):
    resume = clean_resume_pages(["Skills: SQL"])
    with pytest.raises(ValueError, match="loaded semantic model"):
        analyze_match(resume, "Use SQL.", extractor, "full")
