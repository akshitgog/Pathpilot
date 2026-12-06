"""Diagnostic assessment delivery, grading, and student_skills persistence."""

from collections import defaultdict
from decimal import Decimal
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import BadRequestError, NotFoundError
from app.models.assessment import (
    Assessment,
    AssessmentAttempt,
    AssessmentQuestion,
    AssessmentResponse,
    StudentSkill,
)
from app.models.base import utc_now
from app.models.user import User
from app.schemas.assessment import (
    AssessmentQuestionRead,
    AssessmentRead,
    AssessmentResult,
    AssessmentSubmitRequest,
    SkillAssessmentResult,
)


def grade_mcq(
    response_json: dict[str, Any],
    correct_answer_json: dict[str, Any],
    weight: float,
) -> float:
    """Grade a single-choice MCQ response against correct_answer_json."""
    expected = (
        correct_answer_json.get("selected")
        if isinstance(correct_answer_json, dict)
        else None
    )
    if expected is None and isinstance(correct_answer_json, dict):
        expected = correct_answer_json.get("answer") or correct_answer_json.get("correct")

    chosen = response_json.get("selected") if isinstance(response_json, dict) else None
    if expected is None or chosen is None or isinstance(chosen, (list, dict)):
        return 0.0

    if str(chosen).strip() == str(expected).strip():
        return round(float(weight), 2)
    return 0.0


def grade_multi_select(
    response_json: dict[str, Any],
    correct_answer_json: dict[str, Any],
    weight: float,
) -> float:
    """Grade a multi-select response with partial credit and wrong-selection penalty."""
    expected_raw: Any = []
    if isinstance(correct_answer_json, dict):
        expected_raw = (
            correct_answer_json.get("selected")
            or correct_answer_json.get("answers")
            or correct_answer_json.get("correct")
            or []
        )

    if not isinstance(expected_raw, list):
        return 0.0

    expected_set = {str(item).strip() for item in expected_raw if str(item).strip()}
    if not expected_set:
        return 0.0

    chosen_raw = response_json.get("selected") if isinstance(response_json, dict) else None
    if not isinstance(chosen_raw, list):
        return 0.0

    chosen_set = {str(item).strip() for item in chosen_raw if str(item).strip()}
    true_positives = len(chosen_set & expected_set)
    false_positives = len(chosen_set - expected_set)

    ratio = max(0.0, (true_positives - false_positives) / len(expected_set))
    return round(float(weight) * ratio, 2)


def grade_self_rating(
    response_json: dict[str, Any],
    options_json: Any,
    correct_answer_json: Any,
    weight: float,
) -> tuple[float, int]:
    """Grade a self_rating response, returning (earned_score, normalized_percent_0_100)."""
    rating = response_json.get("rating") if isinstance(response_json, dict) else None
    if rating is None or isinstance(rating, bool) or not isinstance(rating, (int, float)):
        raise BadRequestError("Self-rating response must include a numeric 'rating' value")

    rating_val = float(rating)

    min_val = 0.0
    if isinstance(options_json, dict) and "min" in options_json:
        min_val = float(options_json["min"])
    elif isinstance(correct_answer_json, dict) and "min" in correct_answer_json:
        min_val = float(correct_answer_json["min"])

    if isinstance(options_json, dict) and "max" in options_json:
        max_val = float(options_json["max"])
    elif isinstance(correct_answer_json, dict) and "max" in correct_answer_json:
        max_val = float(correct_answer_json["max"])
    else:
        max_val = 100.0 if rating_val > 5.0 else 5.0

    if max_val <= min_val:
        max_val = min_val + 5.0

    clamped = min(max(rating_val, min_val), max_val)
    ratio = (clamped - min_val) / (max_val - min_val)
    normalized_percent = max(0, min(100, round(ratio * 100)))
    earned = round(float(weight) * ratio, 2)
    return earned, normalized_percent


def grade_question_response(
    question_type: str,
    response_json: dict[str, Any],
    options_json: Any,
    correct_answer_json: Any,
    weight: float,
) -> float:
    """Dispatch grading by question type and return earned_score."""
    if question_type == "mcq":
        return grade_mcq(response_json, correct_answer_json, weight)
    if question_type == "multi_select":
        return grade_multi_select(response_json, correct_answer_json, weight)
    if question_type == "self_rating":
        earned, _ = grade_self_rating(response_json, options_json, correct_answer_json, weight)
        return earned
    raise BadRequestError(f"Unsupported question type: {question_type}")


def get_onboarding_assessment(db: Session) -> AssessmentRead:
    """Return the active onboarding diagnostic assessment without leaking answers."""
    stmt = (
        select(Assessment)
        .where(
            Assessment.assessment_type == "onboarding_diagnostic",
            Assessment.is_active.is_(True),
        )
        .options(
            selectinload(Assessment.questions).selectinload(AssessmentQuestion.skill)
        )
    )
    assessment = db.scalar(stmt)
    if assessment is None:
        raise NotFoundError("Onboarding diagnostic assessment not found")

    ordered_questions = sorted(assessment.questions, key=lambda q: q.order_index)
    question_dtos = [
        AssessmentQuestionRead(
            id=q.id,
            skill_id=q.skill_id,
            skill_name=q.skill.name if q.skill is not None else "General",
            question_type=q.question_type,  # type: ignore[arg-type]
            prompt=q.prompt,
            options_json=q.options_json,
            difficulty=q.difficulty,
            weight=float(q.weight),
            order_index=q.order_index,
        )
        for q in ordered_questions
    ]

    return AssessmentRead(
        id=assessment.id,
        slug=assessment.slug,
        title=assessment.title,
        description=assessment.description,
        questions=question_dtos,
    )


def _compute_skill_metrics(agg: dict[str, Any]) -> tuple[int, str, float, float]:
    max_score = float(agg["max"])
    earned_score = float(agg["earned"])
    proficiency = (
        max(0, min(100, round((earned_score / max_score) * 100)))
        if max_score > 0
        else 0
    )
    status = "verified_quiz" if agg["has_quiz"] else "self_reported"
    return proficiency, status, round(earned_score, 2), round(max_score, 2)


def submit_assessment(
    db: Session,
    user: User,
    assessment_id: UUID,
    payload: AssessmentSubmitRequest,
) -> AssessmentResult:
    """Grade submitted responses, persist AssessmentAttempt/Responses, and upsert StudentSkill."""
    stmt = (
        select(Assessment)
        .where(Assessment.id == assessment_id, Assessment.is_active.is_(True))
        .options(
            selectinload(Assessment.questions).selectinload(AssessmentQuestion.skill)
        )
    )
    assessment = db.scalar(stmt)
    if assessment is None:
        raise NotFoundError("Assessment not found")

    questions_by_id = {q.id: q for q in assessment.questions}
    seen_question_ids: set[UUID] = set()
    for item in payload.responses:
        if item.question_id not in questions_by_id:
            raise BadRequestError(f"Question {item.question_id} does not belong to this assessment")
        if item.question_id in seen_question_ids:
            raise BadRequestError(f"Duplicate response for question {item.question_id}")
        seen_question_ids.add(item.question_id)

    now = utc_now()
    attempt = AssessmentAttempt(
        user_id=user.id,
        assessment_id=assessment.id,
        started_at=now,
        submitted_at=now,
    )
    db.add(attempt)
    db.flush()

    skill_aggregates: dict[UUID, dict[str, Any]] = defaultdict(
        lambda: {
            "skill_name": "General",
            "earned": 0.0,
            "max": 0.0,
            "has_quiz": False,
        }
    )

    total_earned = 0.0
    for item in payload.responses:
        question = questions_by_id[item.question_id]
        weight = float(question.weight)
        earned = grade_question_response(
            question.question_type,
            item.response_json,
            question.options_json,
            question.correct_answer_json,
            weight,
        )
        total_earned += earned

        db.add(
            AssessmentResponse(
                attempt_id=attempt.id,
                question_id=question.id,
                response_json=item.response_json,
                earned_score=Decimal(f"{earned:.2f}"),
            )
        )

        agg = skill_aggregates[question.skill_id]
        agg["skill_name"] = question.skill.name if question.skill is not None else "General"
        agg["earned"] += earned
        agg["max"] += weight
        if question.question_type in ("mcq", "multi_select"):
            agg["has_quiz"] = True

    total_possible = sum(float(q.weight) for q in assessment.questions)
    if total_possible <= 0:
        total_possible = sum(float(questions_by_id[item.question_id].weight) for item in payload.responses)

    score_percent = round((total_earned / total_possible) * 100, 2) if total_possible > 0 else 0.0
    attempt.score_percent = Decimal(f"{score_percent:.2f}")

    existing_skills = {
        ss.skill_id: ss
        for ss in db.scalars(
            select(StudentSkill).where(
                StudentSkill.user_id == user.id,
                StudentSkill.skill_id.in_(list(skill_aggregates.keys())),
            )
        ).all()
    }

    skill_results: list[SkillAssessmentResult] = []
    for skill_id, agg in skill_aggregates.items():
        proficiency, status, earned_rounded, max_rounded = _compute_skill_metrics(agg)
        verified_at = now if status == "verified_quiz" else None

        student_skill = existing_skills.get(skill_id)
        if student_skill is None:
            student_skill = StudentSkill(
                user_id=user.id,
                skill_id=skill_id,
                proficiency_level=proficiency,
                assessment_status=status,
                last_verified_at=verified_at,
            )
            db.add(student_skill)
        else:
            student_skill.proficiency_level = proficiency
            student_skill.assessment_status = status
            student_skill.last_verified_at = verified_at

        skill_results.append(
            SkillAssessmentResult(
                skill_id=skill_id,
                skill_name=agg["skill_name"],
                proficiency_level=proficiency,
                assessment_status=status,
                earned_score=earned_rounded,
                max_score=max_rounded,
            )
        )

    skill_results.sort(key=lambda r: r.skill_name)
    db.commit()

    return AssessmentResult(
        attempt_id=attempt.id,
        score_percent=score_percent,
        skill_results=skill_results,
    )


def get_latest_assessment_result(db: Session, user: User) -> AssessmentResult:
    """Return the authenticated user's most recently submitted assessment result."""
    stmt = (
        select(AssessmentAttempt)
        .where(
            AssessmentAttempt.user_id == user.id,
            AssessmentAttempt.submitted_at.is_not(None),
        )
        .options(
            selectinload(AssessmentAttempt.responses)
            .selectinload(AssessmentResponse.question)
            .selectinload(AssessmentQuestion.skill)
        )
        .order_by(AssessmentAttempt.submitted_at.desc(), AssessmentAttempt.started_at.desc())
        .limit(1)
    )
    attempt = db.scalar(stmt)
    if attempt is None:
        raise NotFoundError("No submitted assessment attempts found")

    skill_aggregates: dict[UUID, dict[str, Any]] = defaultdict(
        lambda: {
            "skill_name": "General",
            "earned": 0.0,
            "max": 0.0,
            "has_quiz": False,
        }
    )

    for resp in attempt.responses:
        q = resp.question
        agg = skill_aggregates[q.skill_id]
        agg["skill_name"] = q.skill.name if q.skill is not None else "General"
        agg["earned"] += float(resp.earned_score)
        agg["max"] += float(q.weight)
        if q.question_type in ("mcq", "multi_select"):
            agg["has_quiz"] = True

    skill_results: list[SkillAssessmentResult] = []
    for skill_id, agg in skill_aggregates.items():
        proficiency, status, earned_rounded, max_rounded = _compute_skill_metrics(agg)
        skill_results.append(
            SkillAssessmentResult(
                skill_id=skill_id,
                skill_name=agg["skill_name"],
                proficiency_level=proficiency,
                assessment_status=status,
                earned_score=earned_rounded,
                max_score=max_rounded,
            )
        )

    skill_results.sort(key=lambda r: r.skill_name)
    return AssessmentResult(
        attempt_id=attempt.id,
        score_percent=float(attempt.score_percent or 0),
        skill_results=skill_results,
    )
