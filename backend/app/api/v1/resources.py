"""Learning resource discovery and recommendation endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.career_prep import DifficultyLevel, LearningResourceRead, ResourceType
from app.services import tracker_service

router = APIRouter(prefix="/resources", tags=["resources"])


@router.get(
    "",
    response_model=list[LearningResourceRead],
    summary="List learning resources filtered by skill, difficulty, type, or search query",
)
def list_resources(
    skill_id: UUID | None = Query(default=None),
    difficulty: DifficultyLevel | None = Query(default=None),
    resource_type: ResourceType | None = Query(default=None),
    q: str | None = Query(default=None, max_length=120),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[LearningResourceRead]:
    return tracker_service.list_resources(
        db,
        current_user,
        skill_id=skill_id,
        difficulty=difficulty,
        resource_type=resource_type,
        q=q,
    )
