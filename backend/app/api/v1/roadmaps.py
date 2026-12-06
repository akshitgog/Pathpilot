"""8-semester roadmap generation, retrieval, and task progress endpoints."""

from uuid import UUID

from fastapi import APIRouter, Body, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.roadmap import (
    RoadmapGenerateRequest,
    RoadmapRead,
    TaskProgressUpdateRequest,
    TaskProgressUpdateResponse,
)
from app.services import roadmap_service

router = APIRouter(prefix="/roadmaps", tags=["roadmaps"])


@router.post(
    "/generate",
    response_model=RoadmapRead,
    summary="Generate a new versioned 8-semester personalized roadmap",
)
def generate_roadmap(
    payload: RoadmapGenerateRequest | None = Body(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RoadmapRead:
    reason = payload.generation_reason if payload is not None else "manual_regeneration"
    return roadmap_service.generate_roadmap(db, current_user, generation_reason=reason)


@router.get(
    "/current",
    response_model=RoadmapRead,
    summary="Get the student's active roadmap (auto-generated on first access)",
)
def get_current_roadmap(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RoadmapRead:
    return roadmap_service.get_current_roadmap(db, current_user)


@router.patch(
    "/tasks/{task_id}/progress",
    response_model=TaskProgressUpdateResponse,
    summary="Update task progress status, logged hours, or notes",
)
def update_task_progress(
    task_id: UUID,
    payload: TaskProgressUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TaskProgressUpdateResponse:
    return roadmap_service.update_task_progress(db, current_user, task_id, payload)
