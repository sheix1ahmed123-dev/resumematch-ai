import pytest

from app.services.scorer import skill_overlap, tfidf_similarity


def test_identical_text_has_full_similarity():
    text = "Python developer building SQL reporting tools."
    assert tfidf_similarity(text, text) == pytest.approx(1.0)


def test_related_text_ranks_above_unrelated_text():
    job = "Python SQL reporting pipelines"
    partial = tfidf_similarity("Python SQL dashboards", job)
    unrelated = tfidf_similarity("Pastry baking cakes", job)

    assert partial is not None
    assert unrelated == pytest.approx(0.0)
    assert 0.0 < partial < 1.0


@pytest.mark.parametrize(
    ("left", "right"),
    [("C++", "C#"), (".NET", "net"), ("Node.js", "node")],
)
def test_distinct_technical_terms_stay_distinct(left, right):
    assert tfidf_similarity(left, right) == pytest.approx(0.0)


@pytest.mark.parametrize(
    ("resume", "job"),
    [("", "Python SQL"), ("Python SQL", "!!!")],
)
def test_missing_text_component_is_unavailable(resume, job):
    assert tfidf_similarity(resume, job) is None


def test_overlap_counts_distinct_job_skills():
    resume = ["Python", "SQL", "Git", "Python"]
    job = ["Data quality", "Docker", "Python", "SQL", "SQL"]
    assert skill_overlap(resume, job) == pytest.approx(0.5)


def test_extra_resume_skills_do_not_reduce_overlap():
    assert skill_overlap(["Python", "SQL", "Git"], ["Python"]) == 1.0


def test_no_match_is_zero():
    assert skill_overlap([], ["Docker"]) == 0.0


def test_no_detected_job_skills_is_unavailable():
    assert skill_overlap(["Python"], []) is None
