"""Unit tests for password hashing, reset tokens, JWTs, and RBAC dependencies."""

from datetime import timedelta
from types import SimpleNamespace
import uuid

import pytest

from app.core.config import Settings
from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    generate_reset_token,
    hash_password,
    hash_token,
    require_admin,
    require_roles,
    verify_password,
)


def test_password_hashing_and_verification() -> None:
    plain = "PathPilot@2026!"
    hashed1 = hash_password(plain)
    hashed2 = hash_password(plain)

    assert hashed1 != plain
    assert hashed1 != hashed2
    assert hashed1.startswith("pbkdf2_sha256$")
    assert verify_password(plain, hashed1) is True
    assert verify_password("WrongPassword", hashed1) is False
    assert verify_password(plain, "malformed-hash") is False


def test_reset_token_generation_and_hashing() -> None:
    raw1, digest1 = generate_reset_token()
    raw2, digest2 = generate_reset_token()

    assert raw1 != raw2
    assert digest1 != digest2
    assert digest1 == hash_token(raw1)
    assert len(digest1) == 64


def test_jwt_access_and_refresh_roundtrip_and_validation() -> None:
    user_id = uuid.uuid4()
    access = create_access_token(user_id, "student")
    refresh = create_refresh_token(user_id, "student")

    decoded_access = decode_token(access, expected_type="access")
    decoded_refresh = decode_token(refresh, expected_type="refresh")

    assert decoded_access["sub"] == str(user_id)
    assert decoded_access["role"] == "student"
    assert decoded_refresh["sub"] == str(user_id)

    with pytest.raises(UnauthorizedError):
        decode_token(access, expected_type="refresh")

    with pytest.raises(UnauthorizedError):
        decode_token(refresh, expected_type="access")

    with pytest.raises(UnauthorizedError):
        decode_token("not.a.valid.jwt", expected_type="access")


def test_expired_jwt_raises_unauthorized() -> None:
    expired = create_access_token(
        uuid.uuid4(),
        "student",
        expires_delta=timedelta(seconds=-5),
    )
    with pytest.raises(UnauthorizedError, match="expired"):
        decode_token(expired, expected_type="access")


def test_rbac_dependencies_enforce_roles() -> None:
    student = SimpleNamespace(id=uuid.uuid4(), role="student", is_active=True)
    admin = SimpleNamespace(id=uuid.uuid4(), role="admin", is_active=True)

    assert require_admin(admin) is admin
    with pytest.raises(ForbiddenError):
        require_admin(student)

    dep = require_roles("admin")
    assert dep(admin) is admin
    with pytest.raises(ForbiddenError):
        dep(student)


def test_production_mode_rejects_default_jwt_secret() -> None:
    with pytest.raises(ValueError, match="JWT_SECRET_KEY"):
        Settings(APP_ENV="production", _env_file=None)

    with pytest.raises(ValueError, match="JWT_SECRET_KEY"):
        Settings(
            APP_ENV="production",
            JWT_SECRET_KEY="change-this-to-a-strong-random-secret-at-least-32-chars",
            _env_file=None,
        )

    prod_settings = Settings(
        APP_ENV="production",
        JWT_SECRET_KEY="a-very-strong-random-production-jwt-secret-key",
        _env_file=None,
    )
    assert prod_settings.is_development is False


def test_config_includes_root_env_file() -> None:
    env_files = Settings.model_config.get("env_file")
    assert isinstance(env_files, tuple)
    assert len(env_files) == 2
    assert env_files[1] == ".env"


def test_unexpected_exception_logs_traceback(caplog: pytest.LogCaptureFixture) -> None:
    import logging
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    from app.core.exceptions import register_exception_handlers

    app = FastAPI()
    register_exception_handlers(app)

    @app.get("/boom")
    def _boom() -> None:
        raise RuntimeError("boom-for-test")

    with caplog.at_level(logging.ERROR, logger="pathpilot"):
        client = TestClient(app, raise_server_exceptions=False)
        res = client.get("/boom")

    assert res.status_code == 500
    assert res.json()["error"]["code"] == "internal_error"
    assert any("boom-for-test" in (rec.exc_text or rec.getMessage()) or rec.exc_info for rec in caplog.records)
