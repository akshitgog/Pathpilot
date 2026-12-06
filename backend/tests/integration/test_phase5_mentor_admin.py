"""Integration tests for Phase 5 AI Mentor sessions and Phase 6 Admin Console."""

from collections.abc import Generator
from decimal import Decimal
import uuid

from fastapi.testclient import TestClient
import httpx
import pytest
from sqlalchemy.orm import Session

from app.api.v1 import admin as admin_router_mod
from app.api.v1 import mentor as mentor_router_mod
from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import hash_password
from app.main import create_app
from app.models.roadmap import Roadmap
from app.models.taxonomy import CareerPath, CareerSkill, Skill
from app.models.user import User


@pytest.fixture()
def phase5_client(db_session: Session) -> Generator[TestClient, None, None]:
    test_app = create_app()
    # Ensure Phase 5/6 routers are mounted in this test app regardless of router.py state
    existing_paths = {getattr(r, "path", None) for r in test_app.routes}
    if "/api/v1/mentor/sessions" not in existing_paths:
        test_app.include_router(mentor_router_mod.router, prefix="/api/v1")
    if "/api/v1/admin/ai-config" not in existing_paths:
        test_app.include_router(admin_router_mod.router, prefix="/api/v1")

    def _override_get_db() -> Generator[Session, None, None]:
        yield db_session

    test_app.dependency_overrides[get_db] = _override_get_db
    get_settings.cache_clear()
    with TestClient(test_app) as c:
        yield c
    test_app.dependency_overrides.clear()
    get_settings.cache_clear()


def _create_student_and_admin(
    client: TestClient, db_session: Session
) -> tuple[dict[str, str], dict[str, str], dict[str, str]]:
    s1 = client.post(
        "/api/v1/auth/register",
        json={"name": "Student One", "email": "s1@example.com", "password": "Password123"},
    ).json()
    s2 = client.post(
        "/api/v1/auth/register",
        json={"name": "Student Two", "email": "s2@example.com", "password": "Password123"},
    ).json()

    admin_user = User(
        name="Admin User",
        email="admin.phase5@example.com",
        password_hash=hash_password("AdminPass123"),
        role="admin",
        is_active=True,
    )
    db_session.add(admin_user)
    db_session.commit()

    admin_login = client.post(
        "/api/v1/auth/login",
        json={"email": "admin.phase5@example.com", "password": "AdminPass123"},
    ).json()

    return (
        {"Authorization": f"Bearer {s1['access_token']}"},
        {"Authorization": f"Bearer {s2['access_token']}"},
        {"Authorization": f"Bearer {admin_login['access_token']}"},
    )


def test_mentor_session_lifecycle_ownership_and_fallback(
    phase5_client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    s1_headers, s2_headers, _ = _create_student_and_admin(phase5_client, db_session)

    # Create session as Student 1
    create_res = phase5_client.post(
        "/api/v1/mentor/sessions",
        headers=s1_headers,
        json={"title": "Sem 1 Plan"},
    )
    assert create_res.status_code == 201
    session_id = create_res.json()["id"]

    # List sessions returns wrapper {items: [...]}
    list_res = phase5_client.get("/api/v1/mentor/sessions", headers=s1_headers)
    assert list_res.status_code == 200
    assert len(list_res.json()["items"]) == 1

    # Student 2 cannot read or post to Student 1's session -> 403
    assert (
        phase5_client.get(
            f"/api/v1/mentor/sessions/{session_id}/messages", headers=s2_headers
        ).status_code
        == 403
    )
    assert (
        phase5_client.post(
            f"/api/v1/mentor/sessions/{session_id}/messages",
            headers=s2_headers,
            json={"content": "Sneaky access"},
        ).status_code
        == 403
    )

    # Missing session -> 404
    assert (
        phase5_client.get(
            f"/api/v1/mentor/sessions/{uuid.uuid4()}/messages", headers=s1_headers
        ).status_code
        == 404
    )

    # Mock LiteLLM unreachable -> automatic deterministic_fallback
    from app.services import mentor_service

    class UnreachableClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def post(self, url, **kwargs):
            raise httpx.ConnectError("refused", request=httpx.Request("POST", url))

    monkeypatch.setattr(mentor_service.httpx, "AsyncClient", UnreachableClient)

    msg_res = phase5_client.post(
        f"/api/v1/mentor/sessions/{session_id}/messages",
        headers=s1_headers,
        json={"content": "I am in my first year. What should I learn first?"},
    )
    assert msg_res.status_code == 200
    body = msg_res.json()
    assert body["user_message"]["sender"] == "user"
    assert body["assistant_message"]["sender"] == "assistant"
    assert body["assistant_message"]["mode"] == "deterministic_fallback"
    assert body["assistant_message"]["provider_used"] == "deterministic"

    # History endpoint returns {session, messages}
    hist_res = phase5_client.get(
        f"/api/v1/mentor/sessions/{session_id}/messages", headers=s1_headers
    )
    assert hist_res.status_code == 200
    assert hist_res.json()["session"]["id"] == session_id
    assert len(hist_res.json()["messages"]) == 2

    # Non-owner cannot delete; owner delete removes session and cascades messages
    assert (
        phase5_client.delete(
            f"/api/v1/mentor/sessions/{session_id}", headers=s2_headers
        ).status_code
        == 403
    )
    del_res = phase5_client.delete(
        f"/api/v1/mentor/sessions/{session_id}", headers=s1_headers
    )
    assert del_res.status_code == 200
    assert del_res.json() == {"deleted": True}
    assert (
        phase5_client.get(
            f"/api/v1/mentor/sessions/{session_id}/messages", headers=s1_headers
        ).status_code
        == 404
    )


def test_admin_rbac_ai_config_users_and_crud(
    phase5_client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    s1_headers, _, admin_headers = _create_student_and_admin(phase5_client, db_session)

    # Student blocked with 403 on admin routes; unauthenticated -> 401
    assert phase5_client.get("/api/v1/admin/metrics").status_code == 401
    assert phase5_client.get("/api/v1/admin/metrics", headers=s1_headers).status_code == 403
    assert phase5_client.get("/api/v1/admin/ai-config", headers=s1_headers).status_code == 403
    assert phase5_client.get("/api/v1/admin/users", headers=s1_headers).status_code == 403

    # Admin metrics & AI config
    metrics_res = phase5_client.get("/api/v1/admin/metrics", headers=admin_headers)
    assert metrics_res.status_code == 200
    assert metrics_res.json()["users_count"] == 3

    cfg_res = phase5_client.put(
        "/api/v1/admin/ai-config",
        headers=admin_headers,
        json={
            "ai_enabled": True,
            "routing_mode": "deterministic_only",
            "primary_model": "groq/openai/gpt-oss-20b",
            "fallback_models": ["openrouter/free"],
            "max_context_turns": 8,
        },
    )
    assert cfg_res.status_code == 200
    assert cfg_res.json()["routing_mode"] == "deterministic_only"
    assert cfg_res.json()["max_context_turns"] == 8

    # AI Health check (mocked unreachable)
    from app.services import admin_service

    class DeadGateway:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def get(self, url, **kwargs):
            raise httpx.ConnectError("down", request=httpx.Request("GET", url))

    monkeypatch.setattr(admin_service.httpx, "AsyncClient", DeadGateway)
    health_res = phase5_client.get("/api/v1/admin/ai-health", headers=admin_headers)
    assert health_res.status_code == 200
    assert health_res.json()["litellm_reachable"] is False
    assert health_res.json()["routing_mode"] == "deterministic_only"

    # Admin user listing & update
    users_res = phase5_client.get("/api/v1/admin/users", headers=admin_headers)
    assert users_res.status_code == 200
    s1_row = next(u for u in users_res.json()["items"] if u["email"] == "s1@example.com")
    patch_user = phase5_client.patch(
        f"/api/v1/admin/users/{s1_row['id']}",
        headers=admin_headers,
        json={"is_active": False},
    )
    assert patch_user.status_code == 200
    assert patch_user.json()["is_active"] is False

    # Resource CRUD
    skill = Skill(slug="sql", name="SQL & DBMS", category="core_cs")
    db_session.add(skill)
    db_session.commit()

    create_res = phase5_client.post(
        "/api/v1/admin/resources",
        headers=admin_headers,
        json={
            "skill_id": str(skill.id),
            "title": "PostgreSQL Tutorial",
            "resource_type": "documentation",
            "url": "https://www.postgresql.org/docs/",
            "provider_name": "PostgreSQL",
            "difficulty_level": "beginner",
        },
    )
    assert create_res.status_code == 201
    res_id = create_res.json()["id"]

    upd_res = phase5_client.put(
        f"/api/v1/admin/resources/{res_id}",
        headers=admin_headers,
        json={"title": "PostgreSQL Official Docs"},
    )
    assert upd_res.status_code == 200
    assert upd_res.json()["title"] == "PostgreSQL Official Docs"

    del_res = phase5_client.delete(f"/api/v1/admin/resources/{res_id}", headers=admin_headers)
    assert del_res.status_code == 200
    assert del_res.json()["deleted"] is True

    # Company CRUD
    comp_res = phase5_client.post(
        "/api/v1/admin/companies",
        headers=admin_headers,
        json={
            "slug": "stripe-test",
            "name": "Stripe",
            "role_focus": "Backend SDE",
            "data_confidence": "approximate_subject_to_change",
        },
    )
    assert comp_res.status_code == 201
    comp_id = comp_res.json()["id"]

    assert (
        phase5_client.delete(f"/api/v1/admin/companies/{comp_id}", headers=admin_headers)
        .json()["deleted"]
        is True
    )

    # Project CRUD with skill_ids update returns non-empty skill_ids immediately in PUT response
    skill2 = Skill(slug="fastapi-admin", name="FastAPI", category="web_dev")
    db_session.add(skill2)
    db_session.commit()

    proj_create = phase5_client.post(
        "/api/v1/admin/projects",
        headers=admin_headers,
        json={
            "title": "URL Shortener API",
            "description": "FastAPI + SQLite/Postgres service",
            "difficulty": "beginner",
            "category": "backend",
            "technology_stack": ["Python", "FastAPI"],
            "skill_ids": [str(skill.id)],
        },
    )
    assert proj_create.status_code == 201
    proj_id = proj_create.json()["id"]
    assert proj_create.json()["skill_ids"] == [str(skill.id)]

    proj_update = phase5_client.put(
        f"/api/v1/admin/projects/{proj_id}",
        headers=admin_headers,
        json={
            "title": "URL Shortener Service v2",
            "skill_ids": [str(skill.id), str(skill2.id)],
        },
    )
    assert proj_update.status_code == 200
    assert set(proj_update.json()["skill_ids"]) == {str(skill.id), str(skill2.id)}

    assert (
        phase5_client.delete(f"/api/v1/admin/projects/{proj_id}", headers=admin_headers)
        .json()["deleted"]
        is True
    )


def test_admin_user_role_password_reset_and_careers_crud_conflict(
    phase5_client: TestClient, db_session: Session
) -> None:
    _, _, admin_headers = _create_student_and_admin(phase5_client, db_session)

    # Admin updates user role and resets password
    users_res = phase5_client.get("/api/v1/admin/users", headers=admin_headers)
    assert users_res.status_code == 200
    s2_row = next(u for u in users_res.json()["items"] if u["email"] == "s2@example.com")

    patch_res = phase5_client.patch(
        f"/api/v1/admin/users/{s2_row['id']}",
        headers=admin_headers,
        json={"role": "admin", "reset_password": "ResetPassword123!"},
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["role"] == "admin"

    # User can log in with the reset password and now holds admin role
    relogin = phase5_client.post(
        "/api/v1/auth/login",
        json={"email": "s2@example.com", "password": "ResetPassword123!"},
    )
    assert relogin.status_code == 200
    assert relogin.json()["user"]["role"] == "admin"

    # Careers CRUD: create, duplicate slug 409, update (with CareerSkill eager load), delete
    career_create = phase5_client.post(
        "/api/v1/admin/careers",
        headers=admin_headers,
        json={
            "slug": "ml-engineer-test",
            "name": "ML Engineer",
            "description": "Build and deploy ML systems",
            "typical_roles": ["ML Engineer"],
            "is_active": True,
        },
    )
    assert career_create.status_code == 201
    career_id = career_create.json()["id"]

    dup_career = phase5_client.post(
        "/api/v1/admin/careers",
        headers=admin_headers,
        json={"slug": "ml-engineer-test", "name": "Duplicate ML"},
    )
    assert dup_career.status_code == 409

    # Attach a CareerSkill so update_career exercises CareerSkill.skill eager loading
    skill = Skill(slug="ml-math", name="Linear Algebra", category="data_ml")
    db_session.add(skill)
    db_session.flush()
    db_session.add(
        CareerSkill(
            career_id=uuid.UUID(career_id),
            skill_id=skill.id,
            required_level=70,
            priority_weight=Decimal("1.000"),
            is_mandatory=True,
        )
    )
    db_session.commit()

    career_update = phase5_client.put(
        f"/api/v1/admin/careers/{career_id}",
        headers=admin_headers,
        json={"name": "Applied ML Engineer", "is_active": True},
    )
    assert career_update.status_code == 200
    assert career_update.json()["name"] == "Applied ML Engineer"
    assert len(career_update.json()["required_skills"]) == 1
    assert career_update.json()["required_skills"][0]["skill_slug"] == "ml-math"

    # Unreferenced career deletes cleanly
    career_del = phase5_client.delete(
        f"/api/v1/admin/careers/{career_id}", headers=admin_headers
    )
    assert career_del.status_code == 200
    assert career_del.json()["deleted"] is True

    # Career referenced by a Roadmap returns 409 Conflict instead of 500
    ref_career = CareerPath(
        slug="referenced-career",
        name="Referenced Career",
        description="Has active roadmap",
        typical_roles=["Backend Engineer"],
        is_active=True,
    )
    db_session.add(ref_career)
    db_session.flush()
    db_session.add(
        Roadmap(
            user_id=uuid.UUID(s2_row["id"]),
            career_id=ref_career.id,
            version=1,
            status="active",
            generation_reason="initial_generation",
        )
    )
    db_session.commit()

    conflict_del = phase5_client.delete(
        f"/api/v1/admin/careers/{ref_career.id}", headers=admin_headers
    )
    assert conflict_del.status_code == 409
