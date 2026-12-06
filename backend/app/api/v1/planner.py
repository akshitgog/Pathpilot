"""Adaptive weekly study planner endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.planner import (
    UpdateWeeklyPlanItemRequest,
    WeeklyPlanItemRead,
    WeeklyPlanRead,
)
from app.services import planner_service

router = APIRouter(prefix="/planner", tags=["planner"])


@router.get(
    "/weekly",
    response_model=WeeklyPlanRead,
    summary="Get the current week's adaptive study plan",
)
def get_weekly_plan(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> WeeklyPlanRead:
    return planner_service.get_weekly_plan(db, current_user)


@router.post(
    "/weekly/generate",
    response_model=WeeklyPlanRead,
    summary="Generate or refresh the current week's study plan",
)
def generate_weekly_plan(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> WeeklyPlanRead:
    return planner_service.generate_weekly_plan_for_user(db, current_user)


@router.patch(
    "/weekly/items/{item_id}",
    response_model=WeeklyPlanItemRead,
    summary="Update completion, day slot, or hours for a weekly plan item",
)
def update_weekly_plan_item(
    item_id: UUID,
    payload: UpdateWeeklyPlanItemRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> WeeklyPlanItemRead:
    return planner_service.update_weekly_plan_item(db, current_user, item_id, payload)
