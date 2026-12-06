"""Portfolio project recommendation and student progress tracker endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.career_prep import (
    DifficultyLevel,
    ProjectRead,
    ProjectStatus,
    ProjectStatusUpdateRequest,
)
from app.services import tracker_service

router = APIRouter(prefix="/projects", tags=["projects"])


@router.get(
    "",
    response_model=list[ProjectRead],
    summary="List portfolio projects with skill readiness and student tracking status",
)
def list_projects(
    difficulty: DifficultyLevel | None = Query(default=None),
    career_id: UUID | None = Query(default=None),
    status: ProjectStatus | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ProjectRead]:
    return tracker_service.list_projects(
        db,
        current_user,
        difficulty=difficulty,
        career_id=career_id,
        status=status,
    )


@router.patch(
    "/{project_id}/status",
    response_model=ProjectRead,
    summary="Update the authenticated student's status, repo URL, or notes for a project",
)
def update_project_status(
    project_id: UUID,
    payload: ProjectStatusUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectRead:
    return tracker_service.update_project_status(db, current_user, project_id, payload)
