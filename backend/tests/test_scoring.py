import pytest
from app.scoring.engine import calculate_scores, normalize_ratio, normalize_scale


def test_normalize_ratio_basic():
    assert normalize_ratio(100, 0, 100) == 100.0
    assert normalize_ratio(0, 0, 100) == 0.0
    assert normalize_ratio(50, 0, 100) == 50.0


def test_normalize_ratio_equal():
    assert normalize_ratio(50, 50, 50) == 50.0


def test_normalize_scale():
    assert normalize_scale(5.0, 5.0) == 100.0
    assert normalize_scale(2.5, 5.0) == 50.0
    assert normalize_scale(0, 5.0) == 0.0


def test_calculate_scores_returns_structure():
    molina = {
        "quality_score": 3.39,
        "medicaid_members": 5000000,
        "states_served": 21,
        "hedis_rating": 3.39,
        "medicaid_focus": 90,
    }
    centene = {
        "quality_score": 3.00,
        "medicaid_members": 13003500,
        "states_served": 30,
        "hedis_rating": 3.00,
        "medicaid_focus": 60,
    }
    result = calculate_scores(molina, centene)

    assert "molina" in result
    assert "centene" in result
    assert "winner" in result
    assert "explanation" in result
    assert "methodology" in result

    assert result["molina"]["composite_score"] > 0
    assert result["centene"]["composite_score"] > 0
    assert len(result["molina"]["breakdown"]) == 5
    assert len(result["centene"]["breakdown"]) == 5


def test_calculate_scores_winner_not_hardcoded():
    molina_wins = {
        "quality_score": 5.0,
        "medicaid_members": 50000000,
        "states_served": 50,
        "hedis_rating": 5.0,
        "medicaid_focus": 100,
    }
    centene_low = {
        "quality_score": 1.0,
        "medicaid_members": 1000000,
        "states_served": 5,
        "hedis_rating": 1.0,
        "medicaid_focus": 10,
    }
    result = calculate_scores(molina_wins, centene_low)
    assert result["winner"] == "Molina Healthcare"

    result2 = calculate_scores(centene_low, molina_wins)
    assert result2["winner"] == "Centene Corporation"


def test_weights_sum_to_one():
    from app.scoring.engine import METRIC_WEIGHTS
    assert abs(sum(METRIC_WEIGHTS.values()) - 1.0) < 0.001


def test_composite_score_equals_sum_of_weighted():
    molina = {
        "quality_score": 3.39,
        "medicaid_members": 5000000,
        "states_served": 21,
        "hedis_rating": 3.39,
        "medicaid_focus": 90,
    }
    centene = {
        "quality_score": 3.00,
        "medicaid_members": 13003500,
        "states_served": 30,
        "hedis_rating": 3.00,
        "medicaid_focus": 60,
    }
    result = calculate_scores(molina, centene)

    for payor_key in ["molina", "centene"]:
        expected = sum(item["weighted_score"] for item in result[payor_key]["breakdown"])
        assert abs(result[payor_key]["composite_score"] - round(expected, 2)) < 0.01
