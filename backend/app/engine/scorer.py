"""5-factor weighted priority scoring and structured recommendation explanations."""

from collections.abc import Mapping, Sequence
import math
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ScoringWeights(BaseModel):
    """Configurable weights for the 5-factor priority formula (sum = 1.0)."""

    w1_career_relevance: float = Field(default=0.30, ge=0.0, le=1.0)
    w2_skill_gap: float = Field(default=0.25, ge=0.0, le=1.0)
    w3_prerequisite_importance: float = Field(default=0.20, ge=0.0, le=1.0)
    w4_academic_relevance: float = Field(default=0.15, ge=0.0, le=1.0)
    w5_time_feasibility: float = Field(default=0.10, ge=0.0, le=1.0)

    @model_validator(mode="after")
    def _validate_sum(self) -> "ScoringWeights":
        total = (
            self.w1_career_relevance
            + self.w2_skill_gap
            + self.w3_prerequisite_importance
            + self.w4_academic_relevance
            + self.w5_time_feasibility
        )
        if abs(total - 1.0) > 1e-4:
            raise ValueError(f"ScoringWeights must sum to 1.0 (got {total:.4f})")
        return self


class TaskScoringContext(BaseModel):
    """Input context used to score a single task and build its explanation."""

    model_config = ConfigDict(from_attributes=True)

    title: str
    description: str = ""
    primary_skill_name: str = "General"
    category: str = "fundamentals"
    difficulty: str = "beginner"
    recommended_semester_min: int = Field(default=1, ge=1, le=8)
    recommended_semester_max: int = Field(default=8, ge=1, le=8)
    estimated_hours: int = Field(default=6, ge=1)

    # Student & career context
    current_semester: int = Field(default=1, ge=1, le=8)
    available_hours_per_week: int = Field(default=10, ge=1, le=80)
    programming_experience: str = "beginner"
    career_name: str = "Target Career"

    # Skill alignment
    is_career_skill: bool = True
    unlocks_career_task: bool = False
    skill_weight: float = Field(default=0.5, ge=0.0, le=1.0)
    is_mandatory: bool = False
    required_level: int = Field(default=70, ge=1, le=100)
    current_level: int | None = Field(default=None, ge=0, le=100)
    assessment_status: str = "not_assessed"

    # DAG context
    direct_dependents_count: int = Field(default=0, ge=0)
    transitive_dependents_count: int = Field(default=0, ge=0)
    prerequisite_titles: list[str] = Field(default_factory=list)
    downstream_titles: list[str] = Field(default_factory=list)
    assigned_semester: int | None = Field(default=None, ge=1, le=8)


class StructuredExplanation(BaseModel):
    """Human-readable recommendation explanation per prd.txt §9.4 & Master Prompt §8G."""

    what_to_do: str
    why_recommended: str
    skill_developed: str
    prerequisites_needed: list[str] = Field(default_factory=list)
    estimated_effort: str
    what_next: str
    score_breakdown: dict[str, float] = Field(default_factory=dict)


def _compute_factors(ctx: TaskScoringContext) -> dict[str, float]:
    """Compute the 5 normalized [0.0, 1.0] scoring factors."""
    # 1. Career relevance
    if ctx.is_career_skill:
        career_relevance = min(1.0, 0.85 * ctx.skill_weight + (0.15 if ctx.is_mandatory else 0.0))
    elif ctx.unlocks_career_task:
        career_relevance = 0.45
    else:
        career_relevance = 0.15

    # 2. Skill gap urgency
    if ctx.is_career_skill:
        if ctx.assessment_status == "not_assessed" or ctx.current_level is None:
            skill_gap_factor = 1.0
        else:
            gap = max(0, ctx.required_level - ctx.current_level)
            skill_gap_factor = min(1.0, gap / max(1, ctx.required_level))
    else:
        if ctx.assessment_status == "not_assessed" or ctx.current_level is None:
            skill_gap_factor = 0.30
        else:
            skill_gap_factor = max(0.0, min(1.0, (60 - ctx.current_level) / 60.0))

    # 3. Prerequisite importance (how many downstream tasks this unlocks)
    direct_part = min(1.0, ctx.direct_dependents_count / 4.0)
    transitive_part = min(1.0, ctx.transitive_dependents_count / 15.0)
    prereq_importance = 0.6 * direct_part + 0.4 * transitive_part

    # 4. Academic relevance (alignment with current semester; catch-up keeps >= 0.5)
    sem_min = ctx.recommended_semester_min
    sem_max = max(sem_min, ctx.recommended_semester_max)
    cur = ctx.current_semester
    if sem_min <= cur <= sem_max:
        academic_relevance = 1.0
    elif cur > sem_max:
        academic_relevance = max(0.5, 1.0 - 0.1 * (cur - sem_max))
    else:
        academic_relevance = max(0.1, 1.0 - 0.2 * (sem_min - cur))

    # 5. Time feasibility
    hours = max(1, ctx.estimated_hours)
    budget = max(1, ctx.available_hours_per_week)
    base_ratio = min(1.0, budget / hours)
    if ctx.programming_experience in {"none", "beginner"} and ctx.difficulty == "advanced":
        time_feasibility = max(0.1, base_ratio * 0.85)
    else:
        time_feasibility = max(0.1, base_ratio)

    return {
        "career_relevance": round(career_relevance, 4),
        "skill_gap": round(skill_gap_factor, 4),
        "prerequisite_importance": round(prereq_importance, 4),
        "academic_relevance": round(academic_relevance, 4),
        "time_feasibility": round(time_feasibility, 4),
    }


def _build_explanation(
    ctx: TaskScoringContext,
    factors: dict[str, float],
    priority_score: float,
) -> StructuredExplanation:
    """Build deterministic structured explanation fields for a scored task."""
    what_to_do = (
        f"{ctx.title}: {ctx.description.strip()}" if ctx.description.strip() else ctx.title
    )

    reasons: list[str] = []
    if ctx.is_career_skill:
        req_tag = "Mandatory" if ctx.is_mandatory else "Recommended"
        reasons.append(f"{req_tag} for your {ctx.career_name} goal")
        if ctx.assessment_status == "not_assessed" or ctx.current_level is None:
            reasons.append(
                f"{ctx.primary_skill_name} is not yet assessed (target {ctx.required_level}%)"
            )
        else:
            gap = max(0, ctx.required_level - ctx.current_level)
            if gap > 0:
                reasons.append(
                    f"closes a {gap}-point gap in {ctx.primary_skill_name} "
                    f"({ctx.current_level}% vs {ctx.required_level}%)"
                )
            else:
                reasons.append(
                    f"reinforces {ctx.primary_skill_name} (currently {ctx.current_level}%)"
                )
    elif ctx.unlocks_career_task:
        reasons.append(
            f"Foundational prerequisite unlocking core {ctx.career_name} milestones"
        )
    else:
        reasons.append(f"Builds supporting breadth in {ctx.primary_skill_name}")

    if ctx.recommended_semester_min <= ctx.current_semester <= max(
        ctx.recommended_semester_min, ctx.recommended_semester_max
    ):
        reasons.append(f"fits Semester {ctx.current_semester} timing")
    elif ctx.current_semester > ctx.recommended_semester_max:
        reasons.append(
            f"high-priority catch-up foundation from Sem {ctx.recommended_semester_min}"
        )
    else:
        reasons.append(f"prepares you for Sem {ctx.recommended_semester_min} milestones")

    if ctx.direct_dependents_count > 0:
        reasons.append(
            f"directly unlocks {ctx.direct_dependents_count} downstream "
            f"task{'s' if ctx.direct_dependents_count != 1 else ''}"
        )

    why_recommended = "; ".join(reasons) + "."

    if not ctx.is_career_skill:
        if ctx.assessment_status == "not_assessed" or ctx.current_level is None:
            skill_developed = f"{ctx.primary_skill_name} (Not Assessed; supporting skill)"
        else:
            skill_developed = (
                f"{ctx.primary_skill_name} (Current {ctx.current_level}%; supporting skill)"
            )
    elif ctx.assessment_status == "not_assessed" or ctx.current_level is None:
        skill_developed = f"{ctx.primary_skill_name} (Not Assessed -> target {ctx.required_level}%)"
    else:
        gap = max(0, ctx.required_level - ctx.current_level)
        if gap > 0:
            skill_developed = (
                f"{ctx.primary_skill_name} (Current {ctx.current_level}% -> "
                f"target {ctx.required_level}%, gap {gap})"
            )
        else:
            skill_developed = (
                f"{ctx.primary_skill_name} (Target met at {ctx.current_level}% / "
                f"{ctx.required_level}%)"
            )

    weeks = max(1, math.ceil(ctx.estimated_hours / max(1, ctx.available_hours_per_week)))
    estimated_effort = (
        f"{ctx.estimated_hours} hours (~{weeks} week{'s' if weeks != 1 else ''} "
        f"at {ctx.available_hours_per_week} hrs/week)"
    )

    if ctx.downstream_titles:
        preview = ", ".join(ctx.downstream_titles[:3])
        if len(ctx.downstream_titles) > 3:
            preview += f" (+{len(ctx.downstream_titles) - 3} more)"
        what_next = f"Unlocks: {preview}."
    else:
        what_next = "Apply this milestone in a project or advance to the next semester goal."

    breakdown = dict(factors)
    breakdown["priority_score"] = priority_score

    return StructuredExplanation(
        what_to_do=what_to_do,
        why_recommended=why_recommended,
        skill_developed=skill_developed,
        prerequisites_needed=list(ctx.prerequisite_titles),
        estimated_effort=estimated_effort,
        what_next=what_next,
        score_breakdown=breakdown,
    )


def score_task(
    context: TaskScoringContext | Mapping[str, Any],
    weights: ScoringWeights | None = None,
) -> tuple[float, StructuredExplanation]:
    """Score a task with 5 weighted factors and produce a structured explanation.

    Returns `(priority_score, structured_explanation)` with `priority_score` in
    `[0.0, 1.0]` rounded to 3 decimal places to match `Numeric(5, 3)` storage.
    """
    ctx = (
        context
        if isinstance(context, TaskScoringContext)
        else TaskScoringContext.model_validate(context)
    )
    active_weights = weights or ScoringWeights()
    factors = _compute_factors(ctx)

    raw_score = (
        active_weights.w1_career_relevance * factors["career_relevance"]
        + active_weights.w2_skill_gap * factors["skill_gap"]
        + active_weights.w3_prerequisite_importance * factors["prerequisite_importance"]
        + active_weights.w4_academic_relevance * factors["academic_relevance"]
        + active_weights.w5_time_feasibility * factors["time_feasibility"]
    )
    priority_score = round(max(0.0, min(1.0, raw_score)), 3)
    explanation = _build_explanation(ctx, factors, priority_score)
    return priority_score, explanation
