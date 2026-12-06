"""Diagnostic assessment delivery, submission, and latest result endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.assessment import (
    AssessmentRead,
    AssessmentResult,
    AssessmentSubmitRequest,
)
from app.services import assessment_service

router = APIRouter(prefix="/assessments", tags=["assessments"])


@router.get(
    "/onboarding",
    response_model=AssessmentRead,
    summary="Get the active onboarding diagnostic assessment without answer keys",
)
def get_onboarding_assessment(
    _current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AssessmentRead:
    return assessment_service.get_onboarding_assessment(db)


@router.get(
    "/latest",
    response_model=AssessmentResult,
    summary="Get the authenticated user's latest completed assessment result",
)
def get_latest_assessment(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AssessmentResult:
    return assessment_service.get_latest_assessment_result(db, current_user)


@router.post(
    "/{assessment_id}/submit",
    response_model=AssessmentResult,
    summary="Submit and grade an assessment attempt",
)
def submit_assessment(
    assessment_id: UUID,
    payload: AssessmentSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AssessmentResult:
    return assessment_service.submit_assessment(db, current_user, assessment_id, payload)
