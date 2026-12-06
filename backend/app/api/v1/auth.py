"""Authentication, session refresh, and password reset endpoints."""

from fastapi import APIRouter, Body, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.auth import (
    AuthResponse,
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    LoginRequest,
    LogoutRequest,
    MessageResponse,
    RefreshTokenRequest,
    RegisterRequest,
    ResetPasswordRequest,
    UserRead,
)
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new student account",
)
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> AuthResponse:
    return auth_service.register_user(db, payload)


@router.post(
    "/login",
    response_model=AuthResponse,
    summary="Sign in with email and password",
)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> AuthResponse:
    return auth_service.login_user(db, payload)


@router.post(
    "/refresh",
    response_model=AuthResponse,
    summary="Refresh access and refresh JWT tokens",
)
def refresh(payload: RefreshTokenRequest, db: Session = Depends(get_db)) -> AuthResponse:
    return auth_service.refresh_auth_tokens(db, payload)


@router.post(
    "/logout",
    response_model=MessageResponse,
    summary="Log out the current session",
)
def logout(
    payload: LogoutRequest | None = Body(default=None),
    current_user: User = Depends(get_current_user),
) -> MessageResponse:
    return auth_service.logout_user(current_user, payload)


@router.get(
    "/me",
    response_model=UserRead,
    summary="Get the authenticated user's account details",
)
def me(current_user: User = Depends(get_current_user)) -> UserRead:
    return UserRead.model_validate(current_user)


@router.post(
    "/forgot-password",
    response_model=ForgotPasswordResponse,
    summary="Generate a single-use password reset token",
)
def forgot_password(
    payload: ForgotPasswordRequest,
    db: Session = Depends(get_db),
) -> ForgotPasswordResponse:
    return auth_service.request_password_reset(db, payload)


@router.post(
    "/reset-password",
    response_model=MessageResponse,
    summary="Reset password using a single-use reset token",
)
def reset_password(
    payload: ResetPasswordRequest,
    db: Session = Depends(get_db),
) -> MessageResponse:
    return auth_service.reset_password(db, payload)
