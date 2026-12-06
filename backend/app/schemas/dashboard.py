"""Pydantic v2 DTOs for the aggregated student dashboard."""

from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.planner import WeeklyPlanRead
from app.schemas.profile import StudentProfileRead
from app.schemas.roadmap import RecommendedActionRead, SemesterSummaryRead
from app.schemas.skill_analysis import SkillGapItemRead


class DashboardResponse(BaseModel):
    profile: StudentProfileRead
    roadmap_id: UUID | None = None
    roadmap_version: int | None = None
    overall_progress_percent: float
    current_semester_progress_percent: float
    career_readiness_percent: float
    assessed_skills_count: int
    not_assessed_skills_count: int
    total_required_skills: int
    completed_tasks_count: int
    in_progress_tasks_count: int
    needs_revision_tasks_count: int
    total_tasks_count: int
    semester_summaries: list[SemesterSummaryRead] = Field(default_factory=list)
    top_skill_gaps: list[SkillGapItemRead] = Field(default_factory=list)
    next_actions: list[RecommendedActionRead] = Field(default_factory=list)
    weekly_plan: WeeklyPlanRead | None = None
