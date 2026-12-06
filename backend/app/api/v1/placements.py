"""Company placement profiles and preparation tracking endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.career_prep import (
    CompanyPrepUpdateRequest,
    CompanyProfileRead,
)
from app.services import tracker_service

router = APIRouter(prefix="/placements", tags=["placements"])


@router.get(
    "/companies",
    response_model=list[CompanyProfileRead],
    summary="List company placement profiles with source attribution, confidence, and student prep state",
)
def list_company_profiles(
    q: str | None = Query(default=None, max_length=120),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[CompanyProfileRead]:
    return tracker_service.list_company_profiles(db, current_user, q=q)


@router.patch(
    "/companies/{company_id}/prep",
    response_model=CompanyProfileRead,
    summary="Update placement readiness status and prep checklist state for a company",
)
def update_company_prep(
    company_id: UUID,
    payload: CompanyPrepUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CompanyProfileRead:
    return tracker_service.update_company_prep(db, current_user, company_id, payload)
