"""Skill-gap analysis endpoint."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.skill_analysis import SkillAnalysisResponse
from app.services import roadmap_service

router = APIRouter(prefix="/skills", tags=["skills"])


@router.get(
    "/analysis",
    response_model=SkillAnalysisResponse,
    summary="Compute career skill-gap analysis for the authenticated student",
)
def get_skill_analysis(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SkillAnalysisResponse:
    return roadmap_service.get_skill_analysis(db, current_user)
