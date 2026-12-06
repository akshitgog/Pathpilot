"""Pydantic v2 DTOs for skill-gap analysis."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

SkillAssessmentStatus = Literal["not_assessed", "self_reported", "verified_quiz"]
SkillPriorityBucket = Literal["critical_gap", "focus_next", "on_track", "exceeds"]


class SkillGapItemRead(BaseModel):
    skill_id: UUID
    skill_slug: str
    skill_name: str
    category: str
    required_level: int
    current_level: int | None
    assessment_status: SkillAssessmentStatus
    skill_gap: int
    priority_weight: float
    is_mandatory: bool
    needs_assessment: bool
    priority_bucket: SkillPriorityBucket
    prerequisites_met: bool
    missing_prerequisites: list[str] = Field(default_factory=list)
    last_verified_at: datetime | None = None


class SkillAnalysisResponse(BaseModel):
    career_id: UUID
    career_name: str
    overall_readiness_percent: float
    assessed_skills_count: int
    not_assessed_skills_count: int
    total_required_skills: int
    skills: list[SkillGapItemRead] = Field(default_factory=list)
