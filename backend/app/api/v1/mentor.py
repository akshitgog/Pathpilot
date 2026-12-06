"""Context-aware AI Mentor session and message endpoints."""

from uuid import UUID

from fastapi import APIRouter, Body, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.mentor import (
    MentorMessageCreate,
    MentorMessageTurnResponse,
    MentorSessionCreate,
    MentorSessionListResponse,
    MentorSessionMessagesResponse,
    MentorSessionRead,
)
from app.services import mentor_service

router = APIRouter(prefix="/mentor", tags=["mentor"])


@router.get(
    "/sessions",
    response_model=MentorSessionListResponse,
    summary="List the authenticated student's AI mentor chat sessions",
)
def list_sessions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MentorSessionListResponse:
    return mentor_service.list_sessions(db, current_user)


@router.post(
    "/sessions",
    response_model=MentorSessionRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new AI mentor chat session",
)
def create_session(
    payload: MentorSessionCreate | None = Body(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MentorSessionRead:
    return mentor_service.create_session(db, current_user, payload)


@router.get(
    "/sessions/{session_id}/messages",
    response_model=MentorSessionMessagesResponse,
    summary="Get chat history for an owned mentor session",
)
def get_session_messages(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MentorSessionMessagesResponse:
    return mentor_service.get_session_messages(db, current_user, session_id)


@router.post(
    "/sessions/{session_id}/messages",
    response_model=MentorMessageTurnResponse,
    summary="Send a message to the AI mentor with LiteLLM failover and deterministic fallback",
)
async def send_message(
    session_id: UUID,
    payload: MentorMessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MentorMessageTurnResponse:
    return await mentor_service.send_message(db, current_user, session_id, payload)


@router.delete(
    "/sessions/{session_id}",
    summary="Delete an owned AI mentor chat session",
)
def delete_session(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, bool]:
    return mentor_service.delete_session(db, current_user, session_id)
