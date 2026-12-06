"""Structured DSA topic sequence and problem progress tracking endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.career_prep import (
    DsaProblemRead,
    DsaProblemStatusUpdateRequest,
    DsaTopicRead,
)
from app.services import tracker_service

router = APIRouter(prefix="/dsa", tags=["dsa"])


@router.get(
    "/topics",
    response_model=list[DsaTopicRead],
    summary="List ordered DSA topics with prerequisite status, solved counts, and problems",
)
def list_dsa_topics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[DsaTopicRead]:
    return tracker_service.list_dsa_topics(db, current_user)


@router.patch(
    "/problems/{problem_id}/status",
    response_model=DsaProblemRead,
    summary="Update the authenticated student's status and notes for a DSA problem",
)
def update_dsa_problem_status(
    problem_id: UUID,
    payload: DsaProblemStatusUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DsaProblemRead:
    return tracker_service.update_dsa_problem_status(db, current_user, problem_id, payload)
