"""Pydantic v2 DTOs for personalized 8-semester roadmaps and task progress."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

TaskProgressStatus = Literal["not_started", "in_progress", "completed", "needs_revision"]


class TaskExplanationRead(BaseModel):
    what_to_do: str
    why_recommended: str
    skill_developed: str
    prerequisites_needed: list[str] = Field(default_factory=list)
    estimated_effort: str
    what_next: str
    score_breakdown: dict[str, float] | None = None


class RoadmapTaskPrerequisiteRead(BaseModel):
    id: UUID
    title: str
    status: TaskProgressStatus


class RoadmapTaskRead(BaseModel):
    id: UUID
    roadmap_id: UUID
    task_template_id: UUID | None = None
    primary_skill_id: UUID | None = None
    primary_skill_name: str | None = None
    title: str
    description: str
    semester: int
    category: str
    difficulty: str
    estimated_hours: int
    priority_score: float
    is_mandatory: bool
    explanation_text: str
    next_step_text: str
    order_in_semester: int
    status: TaskProgressStatus
    logged_hours: float
    notes: str | None = None
    completion_date: datetime | None = None
    updated_at: datetime | None = None
    is_unlocked: bool
    prerequisites: list[RoadmapTaskPrerequisiteRead] = Field(default_factory=list)
    explanation: TaskExplanationRead | None = None


class SemesterSummaryRead(BaseModel):
    semester: int
    year: int
    total_tasks: int
    completed_tasks: int
    in_progress_tasks: int
    needs_revision_tasks: int
    completion_percent: float
    total_estimated_hours: int
    logged_hours: float


class RoadmapGenerateRequest(BaseModel):
    generation_reason: str = Field(default="manual_regeneration", min_length=1, max_length=120)


class RoadmapRead(BaseModel):
    id: UUID
    user_id: UUID
    career_id: UUID
    career_name: str | None = None
    version: int
    status: Literal["active", "archived"]
    generation_reason: str
    generated_at: datetime
    overall_progress_percent: float
    total_tasks: int
    completed_tasks: int
    tasks: list[RoadmapTaskRead] = Field(default_factory=list)
    semesters: list[SemesterSummaryRead] = Field(default_factory=list)


class TaskProgressUpdateRequest(BaseModel):
    status: TaskProgressStatus
    logged_hours: float | None = Field(default=None, ge=0.0, le=500.0)
    notes: str | None = None


class RecommendedActionRead(BaseModel):
    task_id: UUID
    title: str
    semester: int
    category: str
    difficulty: str
    estimated_hours: int
    priority_score: float
    is_mandatory: bool
    is_unlocked: bool
    status: TaskProgressStatus
    explanation: TaskExplanationRead


class TaskProgressUpdateResponse(BaseModel):
    task: RoadmapTaskRead
    overall_progress_percent: float
    unlocked_task_ids: list[UUID] = Field(default_factory=list)
    next_actions: list[RecommendedActionRead] = Field(default_factory=list)
