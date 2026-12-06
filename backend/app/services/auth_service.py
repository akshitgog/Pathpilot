"""Authentication, session token, and password reset business logic."""

from datetime import timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import BadRequestError, ConflictError, ForbiddenError, UnauthorizedError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    generate_reset_token,
    hash_password,
    hash_token,
    verify_password,
)
from app.models.base import utc_now
from app.models.user import PasswordResetToken, StudentProfile, User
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
from uuid import UUID


def _issue_auth_response(user: User) -> AuthResponse:
    access_token = create_access_token(subject=user.id, role=user.role)
    refresh_token = create_refresh_token(subject=user.id, role=user.role)
    return AuthResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        user=UserRead.model_validate(user),
    )


def register_user(db: Session, payload: RegisterRequest) -> AuthResponse:
    """Register a new student user and auto-create an empty StudentProfile."""
    existing = db.scalar(select(User).where(User.email == payload.email))
    if existing is not None:
        raise ConflictError("An account with this email already exists")

    user = User(
        name=payload.name,
        email=payload.email,
        password_hash=hash_password(payload.password),
        role="student",
        is_active=True,
    )
    db.add(user)
    db.flush()

    profile = StudentProfile(user_id=user.id)
    db.add(profile)
    db.commit()
    db.refresh(user)

    return _issue_auth_response(user)


def login_user(db: Session, payload: LoginRequest) -> AuthResponse:
    """Authenticate user credentials and issue access/refresh JWT tokens."""
    user = db.scalar(select(User).where(User.email == payload.email))
    if user is None or not verify_password(payload.password, user.password_hash):
        raise UnauthorizedError("Invalid email or password")
    if not user.is_active:
        raise ForbiddenError("User account is deactivated")

    return _issue_auth_response(user)


def refresh_auth_tokens(db: Session, payload: RefreshTokenRequest) -> AuthResponse:
    """Validate a refresh token and issue a fresh access/refresh token pair."""
    decoded = decode_token(payload.refresh_token, expected_type="refresh")
    try:
        user_id = UUID(str(decoded["sub"]))
    except ValueError as exc:
        raise UnauthorizedError("Invalid user identifier in refresh token") from exc

    user = db.get(User, user_id)
    if user is None:
        raise UnauthorizedError("User account not found")
    if not user.is_active:
        raise ForbiddenError("User account is deactivated")

    return _issue_auth_response(user)


def logout_user(
    _current_user: User,
    _payload: LogoutRequest | None = None,
) -> MessageResponse:
    """Acknowledge client logout (stateless JWTs are cleared by the client)."""
    return MessageResponse(message="Logged out successfully")


def request_password_reset(
    db: Session,
    payload: ForgotPasswordRequest,
) -> ForgotPasswordResponse:
    """Create a single-use PasswordResetToken; expose raw token only in development."""
    settings = get_settings()
    user = db.scalar(select(User).where(User.email == payload.email))
    dev_token: str | None = None

    if user is not None and user.is_active:
        raw_token, token_hash = generate_reset_token()
        expires_at = utc_now() + timedelta(minutes=settings.PASSWORD_RESET_EXPIRE_MINUTES)
        reset_record = PasswordResetToken(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
        db.add(reset_record)
        db.commit()
        if settings.is_development:
            dev_token = raw_token

    return ForgotPasswordResponse(
        message="If an account with that email exists, a password reset token has been generated.",
        reset_token=dev_token,
    )


def reset_password(db: Session, payload: ResetPasswordRequest) -> MessageResponse:
    """Verify single-use reset token and update the user's password hash."""
    token_hash = hash_token(payload.token)
    reset_record = db.scalar(
        select(PasswordResetToken).where(PasswordResetToken.token_hash == token_hash)
    )
    if reset_record is None:
        raise BadRequestError("Invalid or expired password reset token")
    if reset_record.used_at is not None:
        raise BadRequestError("Password reset token has already been used")

    expires_at = reset_record.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at < utc_now():
        raise BadRequestError("Password reset token has expired")

    user = db.get(User, reset_record.user_id)
    if user is None:
        raise BadRequestError("Invalid password reset token")
    if not user.is_active:
        raise ForbiddenError("User account is deactivated")

    now = utc_now()
    user.password_hash = hash_password(payload.new_password)
    reset_record.used_at = now

    # Mark any other unused reset tokens for this user as consumed
    other_tokens = db.scalars(
        select(PasswordResetToken).where(
            PasswordResetToken.user_id == user.id,
            PasswordResetToken.id != reset_record.id,
            PasswordResetToken.used_at.is_(None),
        )
    ).all()
    for other in other_tokens:
        other.used_at = now

    db.commit()
    return MessageResponse(message="Password has been reset successfully")
