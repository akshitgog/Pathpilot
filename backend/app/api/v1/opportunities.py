"""Internship, hackathon, and external opportunity prep tracking endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.career_prep import (
    OpportunityProgressUpdateRequest,
    OpportunityRead,
    OpportunityType,
)
from app.services import tracker_service

router = APIRouter(prefix="/opportunities", tags=["opportunities"])


@router.get(
    "",
    response_model=list[OpportunityRead],
    summary="List internship guides, hackathon guides, and external opportunity listings",
)
def list_opportunities(
    opportunity_type: OpportunityType | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[OpportunityRead]:
    return tracker_service.list_opportunities(
        db,
        current_user,
        opportunity_type=opportunity_type,
    )


@router.patch(
    "/{opportunity_id}/progress",
    response_model=OpportunityRead,
    summary="Update preparation status and checklist state for an opportunity",
)
def update_opportunity_progress(
    opportunity_id: UUID,
    payload: OpportunityProgressUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OpportunityRead:
    return tracker_service.update_opportunity_progress(
        db, current_user, opportunity_id, payload
    )
