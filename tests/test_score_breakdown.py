from decimal import Decimal

import pytest

from app.services.score_breakdown import build_score_breakdown


def test_full_weights_and_score():
    result = build_score_breakdown("full", 0.5, 0.75, 1.0)
    assert result["score"] == 70.0
    assert [c["weight"] for c in result["components"].values()] == [0.4, 0.4, 0.2]


def test_verified_lightweight_sample():
    result = build_score_breakdown("lightweight", 0.33675243614908756, None, 0.5)
    assert result["score"] == 39.12
    assert result["components"]["tfidf"]["weight"] == pytest.approx(2 / 3)
    assert result["components"]["semantic"]["status"] == "disabled"


def test_zero_overlap_and_unavailable_overlap_are_different():
    zero = build_score_breakdown("full", 1.0, 1.0, 0.0)
    missing = build_score_breakdown("full", 1.0, 1.0, None)
    assert zero["score"] == 80.0
    assert zero["components"]["skills"]["status"] == "used"
    assert missing["score"] == 100.0
    assert missing["components"]["skills"]["status"] == "unavailable"


def test_no_available_components_has_no_score():
    assert build_score_breakdown("lightweight", None, None, None)["score"] is None


def test_displayed_points_reproduce_final_score():
    result = build_score_breakdown("full", 0.3367524361, 0.612345, 0.5)
    points = sum(Decimal(str(c["points"])) for c in result["components"].values())
    assert points == Decimal(str(result["score"]))


def test_lightweight_rejects_accidental_semantic_input():
    with pytest.raises(ValueError):
        build_score_breakdown("lightweight", 0.5, 0.7, 0.5)


@pytest.mark.parametrize("bad_value", [-0.1, 1.1, float("nan")])
def test_rejects_invalid_component_values(bad_value):
    with pytest.raises(ValueError):
        build_score_breakdown("full", bad_value, 0.5, 0.5)
