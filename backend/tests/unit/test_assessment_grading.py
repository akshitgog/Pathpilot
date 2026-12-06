"""Unit tests for MCQ, multi-select partial credit, and self-rating grading."""

import pytest

from app.core.exceptions import BadRequestError
from app.services.assessment_service import (
    grade_mcq,
    grade_multi_select,
    grade_self_rating,
)


def test_grade_mcq() -> None:
    correct = {"selected": "b"}
    assert grade_mcq({"selected": "b"}, correct, weight=2.0) == 2.0
    assert grade_mcq({"selected": "a"}, correct, weight=2.0) == 0.0
    assert grade_mcq({}, correct, weight=2.0) == 0.0
    assert grade_mcq({"selected": ["b"]}, correct, weight=2.0) == 0.0


def test_grade_multi_select_partial_credit_and_penalty() -> None:
    correct = {"selected": ["a", "c"]}

    # Exact match -> full weight
    assert grade_multi_select({"selected": ["a", "c"]}, correct, weight=2.0) == 2.0

    # Half right, no wrong picks -> 50% partial credit
    assert grade_multi_select({"selected": ["a"]}, correct, weight=2.0) == 1.0

    # 1 right, 1 wrong -> (1 - 1) / 2 = 0.0
    assert grade_multi_select({"selected": ["a", "b"]}, correct, weight=2.0) == 0.0

    # 2 right, 1 wrong -> (2 - 1) / 2 = 0.5 of weight
    assert grade_multi_select({"selected": ["a", "b", "c"]}, correct, weight=2.0) == 1.0

    # Selecting all 4 options -> clamped to 0.0
    assert grade_multi_select({"selected": ["a", "b", "c", "d"]}, correct, weight=2.0) == 0.0


def test_grade_self_rating_scales_and_validation() -> None:
    # 0-5 scale
    earned, pct = grade_self_rating(
        {"rating": 3},
        {"min": 0, "max": 5},
        {"min": 0, "max": 5},
        weight=1.0,
    )
    assert earned == 0.6
    assert pct == 60

    earned_max, pct_max = grade_self_rating(
        {"rating": 5},
        {"min": 0, "max": 5},
        {"min": 0, "max": 5},
        weight=2.0,
    )
    assert earned_max == 2.0
    assert pct_max == 100

    # 0-100 scale
    earned_100, pct_100 = grade_self_rating(
        {"rating": 75},
        {"min": 0, "max": 100},
        {},
        weight=1.0,
    )
    assert earned_100 == 0.75
    assert pct_100 == 75

    # Implicit 0-100 scale when rating > 5 and no max specified
    earned_implicit, pct_implicit = grade_self_rating(
        {"rating": 80},
        {},
        {},
        weight=1.0,
    )
    assert earned_implicit == 0.8
    assert pct_implicit == 80

    # Out-of-bounds clamped
    _, pct_clamped = grade_self_rating({"rating": 9}, {"min": 0, "max": 5}, {}, weight=1.0)
    assert pct_clamped == 100

    # Invalid rating raises BadRequestError
    with pytest.raises(BadRequestError):
        grade_self_rating({"rating": "high"}, {"min": 0, "max": 5}, {}, weight=1.0)
    with pytest.raises(BadRequestError):
        grade_self_rating({"rating": True}, {"min": 0, "max": 5}, {}, weight=1.0)
