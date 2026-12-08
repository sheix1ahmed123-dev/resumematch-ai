import os
from decimal import Decimal
from unittest.mock import patch
from uuid import uuid4

import pytest
import spacy

from app.config import MODEL_CACHE, SEMANTIC_MODEL_ID
from app.services.analysis import analyze_submission
from app.services.job_validator import JobInputError, validate_job_description
from app.services.match_analysis import analyze_match
from app.services.pdf_parser import PDFInputError
from app.services.skill_extractor import SkillExtractor
from app.services.text_cleaner import clean_resume_pages


ROLES = {
    "python-backend": {
        "job": "We need a backend developer to build Python APIs with FastAPI and PostgreSQL.",
        "good": "Skills: Python, FastAPI, PostgreSQL\nExperience: Built backend APIs for reporting.",
        "partial": "Skills: Python\nExperience: Wrote scripts to organize weekly files.",
        "unrelated": "Experience: Decorated wedding cakes and baked sourdough bread.",
    },
    "data-analyst": {
        "job": "We need a data analyst to write SQL queries and build reporting dashboards with Excel and Power BI.",
        "good": "Skills: SQL, Excel, Power BI\nExperience: Built reporting dashboards and wrote SQL queries.",
        "partial": "Skills: Excel\nExperience: Maintained a monthly stock list for a shop.",
        "unrelated": "Experience: Repaired bicycles and replaced worn brake cables.",
    },
    "frontend": {
        "job": "We need a frontend developer to build responsive interfaces using React, TypeScript and CSS.",
        "good": "Skills: React, TypeScript, CSS\nExperience: Built responsive frontend interfaces.",
        "partial": "Skills: CSS\nExperience: Updated colours and fonts on an existing page.",
        "unrelated": "Experience: Prepared floral bouquets and arranged wedding centrepieces.",
    },
}


@pytest.fixture(scope="module")
def extractor():
    return SkillExtractor(spacy.load("en_core_web_sm"))


@pytest.fixture(scope="module", params=["lightweight", "full"])
def runtime(request):
    if request.param == "lightweight":
        return "lightweight", None
    if os.getenv("RUN_FULL_MODEL_TESTS") != "1":
        pytest.skip("Set RUN_FULL_MODEL_TESTS=1 for cached full-model sanity checks.")

    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(
        SEMANTIC_MODEL_ID, device="cpu",
        cache_folder=str(MODEL_CACHE), local_files_only=True,
    )
    return "full", model


def score_pair(resume_text, job_text, extractor, runtime):
    mode, model = runtime
    resume = clean_resume_pages([resume_text])
    job = validate_job_description(job_text)
    result = analyze_match(resume, job, extractor, mode, model)
    points = sum(Decimal(str(c["points"])) for c in result["components"].values())
    assert 0 <= result["score"] <= 100
    assert points == Decimal(str(result["score"]))
    return result


@pytest.mark.parametrize("role", list(ROLES))
def test_role_ordering(role, extractor, runtime):
    case = ROLES[role]
    scores = {
        label: score_pair(case[label], case["job"], extractor, runtime)["score"]
        for label in ("good", "partial", "unrelated")
    }
    print(f"{runtime[0]} | {role} | {scores}")
    assert scores["good"] > scores["partial"] > scores["unrelated"], scores


def test_removing_skills_lowers_score(extractor, runtime):
    case = ROLES["python-backend"]
    original = case["good"]
    reduced = original.replace("Python, FastAPI, PostgreSQL", "Python")
    before = score_pair(original, case["job"], extractor, runtime)
    after = score_pair(reduced, case["job"], extractor, runtime)

    print(f"{runtime[0]} | skills removed | {before['score']} -> {after['score']}")
    assert after["components"]["skills"]["value"] < before["components"]["skills"]["value"]
    assert after["score"] < before["score"]


@pytest.mark.parametrize(
    ("resume", "job", "error_type", "code"),
    [
        ("", ROLES["frontend"]["job"], PDFInputError, "no_readable_text"),
        (ROLES["frontend"]["good"], "", JobInputError, "job_too_short"),
        (
            ROLES["frontend"]["good"],
            "qwerty asdfgh zxcvbn plmokn yuiop fghjkl " * 2,
            JobInputError, "job_language",
        ),
    ],
    ids=["empty-resume-text", "empty-job", "gibberish-job"],
)
def test_invalid_pair_never_reaches_scorer(resume, job, error_type, code):
    # Supply synthetic extracted text. Binary PDF behavior has separate tests.
    with patch("app.services.analysis.extract_pdf_pages", return_value=[resume]), \
         patch("app.services.analysis.analyze_match") as scorer:
        with pytest.raises(error_type) as error:
            analyze_submission(b"fixture", job, uuid4(), "lightweight", None)
        assert error.value.code == code
        scorer.assert_not_called()
