"""Career path and skill taxonomy catalog endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.career import CareerPathRead
from app.schemas.skill import SkillRead
from app.services import profile_service

router = APIRouter(tags=["catalog"])


@router.get(
    "/careers",
    response_model=list[CareerPathRead],
    summary="List active career paths and their required skills",
)
def list_careers(db: Session = Depends(get_db)) -> list[CareerPathRead]:
    return profile_service.list_careers(db)


@router.get(
    "/careers/{slug_or_id}",
    response_model=CareerPathRead,
    summary="Get a single career path by slug or UUID",
)
def get_career(slug_or_id: str, db: Session = Depends(get_db)) -> CareerPathRead:
    return profile_service.get_career(db, slug_or_id)


@router.get(
    "/skills",
    response_model=list[SkillRead],
    summary="List all taxonomy skills",
)
def list_skills(db: Session = Depends(get_db)) -> list[SkillRead]:
    return profile_service.list_skills(db)
