"""Password hashing, token utilities, JWT auth, and RBAC dependencies."""

from collections.abc import Callable
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import secrets
from typing import Any
from uuid import UUID

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from jwt import ExpiredSignatureError, InvalidTokenError
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.exceptions import ForbiddenError, UnauthorizedError

_PBKDF2_ALGORITHM = "sha256"
_PBKDF2_ITERATIONS = 260_000
_PBKDF2_PREFIX = "pbkdf2_sha256"

bearer_scheme = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    """Hash a plaintext password using PBKDF2-HMAC-SHA256 with a random 16-byte salt."""
    salt = secrets.token_bytes(16)
    derived = hashlib.pbkdf2_hmac(
        _PBKDF2_ALGORITHM,
        password.encode("utf-8"),
        salt,
        _PBKDF2_ITERATIONS,
    )
    return f"{_PBKDF2_PREFIX}${_PBKDF2_ITERATIONS}${salt.hex()}${derived.hex()}"


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Verify a plaintext password against a stored PBKDF2-HMAC-SHA256 hash."""
    try:
        prefix, iter_str, salt_hex, hash_hex = password_hash.split("$", 3)
        if prefix != _PBKDF2_PREFIX:
            return False
        iterations = int(iter_str)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(hash_hex)
    except (ValueError, TypeError):
        return False

    derived = hashlib.pbkdf2_hmac(
        _PBKDF2_ALGORITHM,
        plain_password.encode("utf-8"),
        salt,
        iterations,
    )
    return hmac.compare_digest(derived, expected)


def hash_token(raw_token: str) -> str:
    """Deterministically hash a single-use reset token with SHA-256."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def generate_reset_token() -> tuple[str, str]:
    """Return (raw_token, sha256_hash) for single-use password reset."""
    raw = secrets.token_urlsafe(32)
    return raw, hash_token(raw)


def _create_jwt_token(
    subject: str | UUID,
    role: str,
    token_type: str,
    expires_delta: timedelta,
    extra_claims: dict[str, Any] | None = None,
) -> str:
    settings = get_settings()
    now = datetime.now(timezone.utc)
    payload: dict[str, Any] = {
        "sub": str(subject),
        "role": role,
        "type": token_type,
        "iat": int(now.timestamp()),
        "exp": int((now + expires_delta).timestamp()),
        "jti": secrets.token_hex(12),
    }
    if extra_claims:
        payload.update(extra_claims)
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_access_token(
    subject: str | UUID,
    role: str,
    extra_claims: dict[str, Any] | None = None,
    expires_delta: timedelta | None = None,
) -> str:
    """Issue a short-lived JWT access token."""
    settings = get_settings()
    delta = expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return _create_jwt_token(subject, role, "access", delta, extra_claims=extra_claims)


def create_refresh_token(
    subject: str | UUID,
    role: str,
    extra_claims: dict[str, Any] | None = None,
    expires_delta: timedelta | None = None,
) -> str:
    """Issue a longer-lived JWT refresh token."""
    settings = get_settings()
    delta = expires_delta or timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    return _create_jwt_token(subject, role, "refresh", delta, extra_claims=extra_claims)


def decode_token(token: str, expected_type: str | None = None) -> dict[str, Any]:
    """Decode and validate a JWT token, optionally enforcing token type."""
    settings = get_settings()
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
    except ExpiredSignatureError as exc:
        raise UnauthorizedError("Token has expired") from exc
    except InvalidTokenError as exc:
        raise UnauthorizedError("Invalid authentication token") from exc

    if expected_type is not None and payload.get("type") != expected_type:
        raise UnauthorizedError(f"Invalid token type; expected {expected_type}")
    if not payload.get("sub"):
        raise UnauthorizedError("Token missing subject claim")
    return payload


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
):
    """FastAPI dependency returning the authenticated active User from a Bearer JWT."""
    from app.models.user import User

    if credentials is None or not credentials.credentials:
        raise UnauthorizedError("Missing Bearer authentication token")

    payload = decode_token(credentials.credentials, expected_type="access")
    try:
        user_id = UUID(str(payload["sub"]))
    except ValueError as exc:
        raise UnauthorizedError("Invalid user identifier in token") from exc

    user = db.get(User, user_id)
    if user is None:
        raise UnauthorizedError("User account not found")
    if not user.is_active:
        raise ForbiddenError("User account is deactivated")
    return user


def require_roles(*allowed_roles: str) -> Callable:
    """Create a FastAPI dependency enforcing that the current user holds an allowed role."""

    def _dependency(current_user=Depends(get_current_user)):
        if current_user.role not in allowed_roles:
            raise ForbiddenError("You do not have permission to perform this action")
        return current_user

    return _dependency


def require_admin(current_user=Depends(get_current_user)):
    """FastAPI dependency ensuring the authenticated user is an admin."""
    if current_user.role != "admin":
        raise ForbiddenError("Admin privileges required")
    return current_user
