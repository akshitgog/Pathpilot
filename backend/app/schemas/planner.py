"""Pydantic v2 DTOs for the adaptive weekly study planner."""

from datetime import date
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

DaySlot = Literal["mon", "tue", "wed", "thu", "fri", "sat", "sun", "flexible"]


class WeeklyPlanItemRead(BaseModel):
    id: UUID
    weekly_plan_id: UUID
    roadmap_task_id: UUID
    task_title: str
    task_semester: int
    task_category: str
    task_difficulty: str
    primary_skill_name: str | None = None
    allocated_hours: float
    day_slot: DaySlot
    is_done: bool
    order_index: int


class WeeklyPlanRead(BaseModel):
    id: UUID
    user_id: UUID
    roadmap_id: UUID
    week_start_date: date
    budget_hours: int
    planned_hours: float
    is_overloaded: bool
    overload_warning: str | None = None
    items: list[WeeklyPlanItemRead] = Field(default_factory=list)


class UpdateWeeklyPlanItemRequest(BaseModel):
    is_done: bool | None = None
    day_slot: DaySlot | None = None
    allocated_hours: float | None = Field(default=None, gt=0.0, le=80.0)
