"""Student profile endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.profile import StudentProfileRead, StudentProfileUpdate
from app.services import profile_service

router = APIRouter(prefix="/profiles", tags=["profiles"])


@router.get(
    "/me",
    response_model=StudentProfileRead,
    summary="Get the authenticated student's profile",
)
def get_my_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> StudentProfileRead:
    return profile_service.get_my_profile(db, current_user)


@router.put(
    "/me",
    response_model=StudentProfileRead,
    summary="Update the authenticated student's profile",
)
def update_my_profile(
    payload: StudentProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> StudentProfileRead:
    return profile_service.update_my_profile(db, current_user, payload)
