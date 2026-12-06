"""Deterministic skill-gap computation, readiness scoring, and prerequisite checks."""

from collections import defaultdict
from collections.abc import Mapping, Sequence
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

AssessmentStatus = Literal["not_assessed", "self_reported", "verified_quiz"]
PriorityBucket = Literal["critical_gap", "focus_next", "on_track", "exceeds"]

_BUCKET_RANK: dict[PriorityBucket, int] = {
    "critical_gap": 0,
    "focus_next": 1,
    "on_track": 2,
    "exceeds": 3,
}


class SkillRequirementInput(BaseModel):
    """Target skill requirement for a career path."""

    model_config = ConfigDict(from_attributes=True)

    skill_id: str | UUID
    skill_slug: str = ""
    skill_name: str
    category: str = "programming"
    required_level: int = Field(ge=1, le=100)
    priority_weight: float = Field(default=0.5, ge=0.0, le=1.0)
    is_mandatory: bool = True


class StudentSkillInput(BaseModel):
    """Student's current recorded skill state."""

    model_config = ConfigDict(from_attributes=True)

    skill_id: str | UUID
    proficiency_level: int | None = Field(default=None, ge=0, le=100)
    assessment_status: AssessmentStatus = "not_assessed"


class SkillGapItem(BaseModel):
    """Per-skill gap breakdown preserving Not Assessed vs 0% distinction."""

    skill_id: str | UUID
    skill_slug: str
    skill_name: str
    category: str
    required_level: int
    current_level: int | None
    assessment_status: AssessmentStatus
    needs_assessment: bool
    skill_gap: int
    priority_weight: float
    is_mandatory: bool
    priority_bucket: PriorityBucket
    prerequisites_met: bool
    missing_prerequisite_skill_ids: list[str | UUID] = Field(default_factory=list)
    missing_prerequisite_names: list[str] = Field(default_factory=list)
    readiness_percent: float


class SkillAnalysisResult(BaseModel):
    """Aggregated career readiness and ordered skill-gap analysis."""

    career_id: str | UUID | None = None
    career_slug: str | None = None
    career_name: str | None = None
    overall_readiness_percent: float
    total_skills: int
    assessed_count: int
    verified_count: int
    self_reported_count: int
    not_assessed_count: int
    critical_gap_count: int
    focus_next_count: int
    on_track_count: int
    exceeds_count: int
    items: list[SkillGapItem] = Field(default_factory=list)


def _classify_bucket(
    *,
    required_level: int,
    current_level: int | None,
    assessment_status: AssessmentStatus,
    skill_gap: int,
    priority_weight: float,
    is_mandatory: bool,
) -> PriorityBucket:
    """Classify a skill into critical_gap, focus_next, on_track, or exceeds."""
    if assessment_status == "not_assessed" or current_level is None:
        if is_mandatory and (skill_gap >= 75 or priority_weight >= 0.80):
            return "critical_gap"
        return "focus_next"

    if current_level > required_level:
        return "exceeds"
    if skill_gap <= 15:
        return "on_track"
    if skill_gap >= 40 or (is_mandatory and skill_gap >= 30):
        return "critical_gap"
    return "focus_next"


def compute_skill_analysis(
    requirements: Sequence[SkillRequirementInput],
    student_skills: Sequence[StudentSkillInput],
    skill_prerequisites: Sequence[tuple[str | UUID, str | UUID]] | None = None,
    *,
    skill_names: Mapping[str | UUID, str] | None = None,
    prereq_min_proficiency: int = 50,
    career_id: str | UUID | None = None,
    career_slug: str | None = None,
    career_name: str | None = None,
) -> SkillAnalysisResult:
    """Compute per-skill gaps, readiness %, priority buckets, and prerequisite flags.

    Args:
        requirements: Target skill requirements for the career path.
        student_skills: Student's current skill records.
        skill_prerequisites: Directed edges `(skill_id, prerequisite_skill_id)`.
        skill_names: Optional lookup mapping skill IDs to display names.
        prereq_min_proficiency: Minimum assessed proficiency to consider a
            prerequisite skill met (capped at the prerequisite's `required_level`
            when it is part of `requirements`).
        career_id: Optional career ID metadata.
        career_slug: Optional career slug metadata.
        career_name: Optional career name metadata.
    """
    student_map: dict[str, StudentSkillInput] = {
        str(entry.skill_id): entry for entry in student_skills
    }
    req_by_key: dict[str, SkillRequirementInput] = {}
    name_by_key: dict[str, str] = {}

    if skill_names:
        for sid, sname in skill_names.items():
            name_by_key[str(sid)] = sname

    deduped_reqs: list[SkillRequirementInput] = []
    for req in requirements:
        key = str(req.skill_id)
        if key not in req_by_key:
            req_by_key[key] = req
            name_by_key[key] = req.skill_name
            deduped_reqs.append(req)

    prereq_map: dict[str, list[str | UUID]] = defaultdict(list)
    if skill_prerequisites:
        seen_edges: set[tuple[str, str]] = set()
        for skill_id, prereq_id in skill_prerequisites:
            s_key, p_key = str(skill_id), str(prereq_id)
            if s_key == p_key or (s_key, p_key) in seen_edges:
                continue
            seen_edges.add((s_key, p_key))
            prereq_map[s_key].append(prereq_id)

    items: list[SkillGapItem] = []
    weighted_readiness_sum = 0.0
    total_weight = 0.0
    unweighted_readiness_sum = 0.0

    assessed_count = 0
    verified_count = 0
    self_reported_count = 0
    not_assessed_count = 0
    bucket_counts: dict[PriorityBucket, int] = {
        "critical_gap": 0,
        "focus_next": 0,
        "on_track": 0,
        "exceeds": 0,
    }

    for req in deduped_reqs:
        s_key = str(req.skill_id)
        recorded = student_map.get(s_key)

        if (
            recorded is None
            or recorded.assessment_status == "not_assessed"
            or recorded.proficiency_level is None
        ):
            current_level: int | None = None
            assessment_status: AssessmentStatus = "not_assessed"
            needs_assessment = True
            skill_gap = req.required_level
            effective_level = 0
            not_assessed_count += 1
        else:
            current_level = recorded.proficiency_level
            assessment_status = recorded.assessment_status
            needs_assessment = False
            skill_gap = max(0, req.required_level - current_level)
            effective_level = current_level
            assessed_count += 1
            if assessment_status == "verified_quiz":
                verified_count += 1
            else:
                self_reported_count += 1

        readiness_ratio = min(1.0, effective_level / req.required_level)
        readiness_percent = round(readiness_ratio * 100.0, 2)

        weight = float(req.priority_weight)
        weighted_readiness_sum += weight * readiness_ratio
        total_weight += weight
        unweighted_readiness_sum += readiness_ratio

        bucket = _classify_bucket(
            required_level=req.required_level,
            current_level=current_level,
            assessment_status=assessment_status,
            skill_gap=skill_gap,
            priority_weight=weight,
            is_mandatory=req.is_mandatory,
        )
        bucket_counts[bucket] += 1

        missing_prereq_ids: list[str | UUID] = []
        missing_prereq_names: list[str] = []
        for prereq_id in prereq_map.get(s_key, []):
            p_key = str(prereq_id)
            prereq_student = student_map.get(p_key)
            prereq_req = req_by_key.get(p_key)
            threshold = (
                min(prereq_min_proficiency, prereq_req.required_level)
                if prereq_req is not None
                else prereq_min_proficiency
            )
            prereq_met = (
                prereq_student is not None
                and prereq_student.assessment_status != "not_assessed"
                and prereq_student.proficiency_level is not None
                and prereq_student.proficiency_level >= threshold
            )
            if not prereq_met:
                missing_prereq_ids.append(prereq_id)
                missing_prereq_names.append(name_by_key.get(p_key, p_key))

        items.append(
            SkillGapItem(
                skill_id=req.skill_id,
                skill_slug=req.skill_slug,
                skill_name=req.skill_name,
                category=req.category,
                required_level=req.required_level,
                current_level=current_level,
                assessment_status=assessment_status,
                needs_assessment=needs_assessment,
                skill_gap=skill_gap,
                priority_weight=weight,
                is_mandatory=req.is_mandatory,
                priority_bucket=bucket,
                prerequisites_met=len(missing_prereq_ids) == 0,
                missing_prerequisite_skill_ids=missing_prereq_ids,
                missing_prerequisite_names=missing_prereq_names,
                readiness_percent=readiness_percent,
            )
        )

    items.sort(
        key=lambda item: (
            _BUCKET_RANK[item.priority_bucket],
            not item.is_mandatory,
            -item.skill_gap,
            -item.priority_weight,
            item.skill_slug or item.skill_name.lower(),
            str(item.skill_id),
        )
    )

    if not deduped_reqs:
        overall_readiness = 0.0
    elif total_weight > 0.0:
        overall_readiness = round((weighted_readiness_sum / total_weight) * 100.0, 2)
    else:
        overall_readiness = round((unweighted_readiness_sum / len(deduped_reqs)) * 100.0, 2)

    return SkillAnalysisResult(
        career_id=career_id,
        career_slug=career_slug,
        career_name=career_name,
        overall_readiness_percent=overall_readiness,
        total_skills=len(deduped_reqs),
        assessed_count=assessed_count,
        verified_count=verified_count,
        self_reported_count=self_reported_count,
        not_assessed_count=not_assessed_count,
        critical_gap_count=bucket_counts["critical_gap"],
        focus_next_count=bucket_counts["focus_next"],
        on_track_count=bucket_counts["on_track"],
        exceeds_count=bucket_counts["exceeds"],
        items=items,
    )
