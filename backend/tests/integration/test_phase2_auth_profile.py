"""Integration tests for Phase 2 auth, RBAC, profile CRUD, catalog, and assessments."""

from datetime import timedelta
from decimal import Decimal
import uuid

from fastapi import Depends
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import hash_password, hash_token, require_admin
from app.main import app as fastapi_app
from app.models.assessment import (
    Assessment,
    AssessmentAttempt,
    AssessmentQuestion,
    AssessmentResponse,
    StudentSkill,
)
from app.models.base import utc_now
from app.models.taxonomy import CareerPath, CareerSkill, Skill
from app.models.user import PasswordResetToken, StudentProfile, User


def _seed_catalog_and_assessment(db: Session) -> dict:
    skill_py = Skill(
        slug="python",
        name="Python",
        category="programming",
        description="Python fundamentals",
    )
    skill_dsa = Skill(
        slug="arrays-strings",
        name="Arrays & Strings",
        category="dsa",
        description="Core problem solving",
    )
    skill_git = Skill(
        slug="git-github",
        name="Git & GitHub",
        category="cloud_devops",
        description="Version control",
    )
    db.add_all([skill_py, skill_dsa, skill_git])
    db.flush()

    career = CareerPath(
        slug="sde",
        name="Software Development Engineer",
        description="Build reliable software systems",
        typical_roles=["SDE-1", "Backend Engineer"],
        is_active=True,
    )
    db.add(career)
    db.flush()

    db.add_all(
        [
            CareerSkill(
                career_id=career.id,
                skill_id=skill_py.id,
                required_level=75,
                priority_weight=Decimal("0.400"),
                is_mandatory=True,
            ),
            CareerSkill(
                career_id=career.id,
                skill_id=skill_dsa.id,
                required_level=80,
                priority_weight=Decimal("0.600"),
                is_mandatory=True,
            ),
        ]
    )

    assessment = Assessment(
        slug="onboarding-diagnostic",
        title="Onboarding Diagnostic",
        description="Baseline assessment",
        assessment_type="onboarding_diagnostic",
        is_active=True,
    )
    db.add(assessment)
    db.flush()

    q1 = AssessmentQuestion(
        assessment_id=assessment.id,
        skill_id=skill_py.id,
        question_type="mcq",
        prompt="Which keyword defines a function in Python?",
        options_json=[{"id": "a", "label": "func"}, {"id": "b", "label": "def"}],
        correct_answer_json={"selected": "b"},
        difficulty="beginner",
        weight=Decimal("1.00"),
        order_index=1,
    )
    q2 = AssessmentQuestion(
        assessment_id=assessment.id,
        skill_id=skill_dsa.id,
        question_type="multi_select",
        prompt="Select O(1) average operations on a hash table:",
        options_json=[
            {"id": "a", "label": "Lookup"},
            {"id": "b", "label": "Insertion"},
            {"id": "c", "label": "Binary search"},
        ],
        correct_answer_json={"selected": ["a", "b"]},
        difficulty="intermediate",
        weight=Decimal("2.00"),
        order_index=2,
    )
    q3 = AssessmentQuestion(
        assessment_id=assessment.id,
        skill_id=skill_git.id,
        question_type="self_rating",
        prompt="How comfortable are you with Git branching?",
        options_json={"min": 0, "max": 5, "labels": {"0": "None", "5": "Fluent"}},
        correct_answer_json={"min": 0, "max": 5},
        difficulty="beginner",
        weight=Decimal("1.00"),
        order_index=3,
    )
    db.add_all([q1, q2, q3])
    db.commit()

    return {
        "career": career,
        "skills": {"py": skill_py, "dsa": skill_dsa, "git": skill_git},
        "assessment": assessment,
        "questions": {"q1": q1, "q2": q2, "q3": q3},
    }


def test_health_endpoint(client: TestClient) -> None:
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_register_duplicate_login_refresh_logout(
    client: TestClient, db_session: Session
) -> None:
    reg_payload = {
        "name": "Aarav Sharma",
        "email": "Aarav@Example.com",
        "password": "StrongPassword123",
    }
    res = client.post("/api/v1/auth/register", json=reg_payload)
    assert res.status_code == 201
    data = res.json()
    assert data["token_type"] == "bearer"
    assert data["access_token"]
    assert data["refresh_token"]
    assert data["user"]["email"] == "aarav@example.com"
    assert data["user"]["role"] == "student"

    # Empty StudentProfile auto-created
    user_id = uuid.UUID(data["user"]["id"])
    profile = db_session.scalar(select(StudentProfile).where(StudentProfile.user_id == user_id))
    assert profile is not None
    assert profile.onboarding_completed is False
    assert profile.degree == "B.Tech"

    # Duplicate email (case-insensitive) -> 409 Conflict
    dup_res = client.post("/api/v1/auth/register", json=reg_payload)
    assert dup_res.status_code == 409

    # Login wrong password -> 401
    bad_login = client.post(
        "/api/v1/auth/login",
        json={"email": "aarav@example.com", "password": "WrongPassword"},
    )
    assert bad_login.status_code == 401

    # Login valid -> 200
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "aarav@example.com", "password": "StrongPassword123"},
    )
    assert login_res.status_code == 200
    login_data = login_res.json()
    assert login_data["user"]["id"] == data["user"]["id"]

    # Refresh with valid refresh_token -> 200
    refresh_res = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": login_data["refresh_token"]},
    )
    assert refresh_res.status_code == 200
    assert refresh_res.json()["access_token"]

    # Refresh with access_token instead of refresh_token -> 401
    bad_refresh = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": login_data["access_token"]},
    )
    assert bad_refresh.status_code == 401

    # Logout -> 200 with bearer, 401 without bearer
    assert client.post("/api/v1/auth/logout").status_code == 401
    logout_res = client.post(
        "/api/v1/auth/logout",
        headers={"Authorization": f"Bearer {login_data['access_token']}"},
        json={"refresh_token": login_data["refresh_token"]},
    )
    assert logout_res.status_code == 200
    assert "logged out" in logout_res.json()["message"].lower()


def test_forgot_and_reset_password_dev_vs_prod(
    client: TestClient,
    db_session: Session,
    monkeypatch,
) -> None:
    client.post(
        "/api/v1/auth/register",
        json={"name": "Priya", "email": "priya@example.com", "password": "OldPassword123"},
    )

    # In production, reset_token must NOT be returned in response
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-prod-secret-key-at-least-32-bytes")
    get_settings.cache_clear()
    prod_res = client.post("/api/v1/auth/forgot-password", json={"email": "priya@example.com"})
    assert prod_res.status_code == 200
    assert prod_res.json()["reset_token"] is None

    # In development, reset_token IS returned and stored hashed in DB
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.delenv("JWT_SECRET_KEY", raising=False)
    get_settings.cache_clear()
    # Unknown email still returns 200 with reset_token=None
    unknown_forgot = client.post(
        "/api/v1/auth/forgot-password", json={"email": "nobody@example.com"}
    )
    assert unknown_forgot.status_code == 200
    assert unknown_forgot.json()["reset_token"] is None

    dev_res = client.post("/api/v1/auth/forgot-password", json={"email": "priya@example.com"})
    assert dev_res.status_code == 200
    raw_token = dev_res.json()["reset_token"]
    assert raw_token

    token_row = db_session.scalar(
        select(PasswordResetToken).where(PasswordResetToken.token_hash == hash_token(raw_token))
    )
    assert token_row is not None
    assert token_row.used_at is None

    # Reset password succeeds
    reset_res = client.post(
        "/api/v1/auth/reset-password",
        json={"token": raw_token, "new_password": "NewPassword456"},
    )
    assert reset_res.status_code == 200

    # Reusing single-use token fails
    reuse_res = client.post(
        "/api/v1/auth/reset-password",
        json={"token": raw_token, "new_password": "AnotherPassword789"},
    )
    assert reuse_res.status_code == 400

    # Old password fails, new password succeeds
    assert (
        client.post(
            "/api/v1/auth/login",
            json={"email": "priya@example.com", "password": "OldPassword123"},
        ).status_code
        == 401
    )
    assert (
        client.post(
            "/api/v1/auth/login",
            json={"email": "priya@example.com", "password": "NewPassword456"},
        ).status_code
        == 200
    )

    # Expired token is rejected
    user = db_session.scalar(select(User).where(User.email == "priya@example.com"))
    assert user is not None
    expired_raw = "expired-raw-token"
    db_session.add(
        PasswordResetToken(
            user_id=user.id,
            token_hash=hash_token(expired_raw),
            expires_at=utc_now() - timedelta(minutes=5),
        )
    )
    db_session.commit()
    expired_res = client.post(
        "/api/v1/auth/reset-password",
        json={"token": expired_raw, "new_password": "AnotherPassword789"},
    )
    assert expired_res.status_code == 400

    # Unknown/malformed reset token is rejected
    unknown_reset = client.post(
        "/api/v1/auth/reset-password",
        json={"token": "completely-unknown-reset-token", "new_password": "AnotherPassword789"},
    )
    assert unknown_reset.status_code == 400

    # Deactivated user cannot reset password even with a valid token
    deact_raw = "deactivated-user-token"
    db_session.add(
        PasswordResetToken(
            user_id=user.id,
            token_hash=hash_token(deact_raw),
            expires_at=utc_now() + timedelta(minutes=10),
        )
    )
    user.is_active = False
    db_session.commit()
    deact_reset = client.post(
        "/api/v1/auth/reset-password",
        json={"token": deact_raw, "new_password": "AnotherPassword789"},
    )
    assert deact_reset.status_code == 403


def test_rbac_401_and_403(client: TestClient, db_session: Session) -> None:
    # 401 when unauthenticated
    assert client.get("/api/v1/auth/me").status_code == 401
    assert client.get("/api/v1/profiles/me").status_code == 401
    assert client.get("/api/v1/assessments/onboarding").status_code == 401

    # Register student and create an admin user
    reg = client.post(
        "/api/v1/auth/register",
        json={"name": "Student", "email": "student@example.com", "password": "Password123"},
    ).json()
    student_headers = {"Authorization": f"Bearer {reg['access_token']}"}

    admin = User(
        name="Admin",
        email="admin@example.com",
        password_hash=hash_password("AdminPass123"),
        role="admin",
        is_active=True,
    )
    db_session.add(admin)
    db_session.commit()

    admin_login = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "AdminPass123"},
    ).json()
    admin_headers = {"Authorization": f"Bearer {admin_login['access_token']}"}

    # Verify require_admin enforces 403 for student and 200 for admin
    route_path = "/api/v1/_test_admin_only"
    if not any(getattr(r, "path", None) == route_path for r in fastapi_app.routes):

        @fastapi_app.get(route_path, include_in_schema=False)
        def _test_admin_only(current_admin: User = Depends(require_admin)):
            return {"admin_id": str(current_admin.id)}

    assert client.get(route_path, headers=student_headers).status_code == 403
    assert client.get(route_path, headers=admin_headers).status_code == 200

    # Deactivated user gets 403 on protected endpoints and login
    student_user = db_session.scalar(select(User).where(User.email == "student@example.com"))
    assert student_user is not None
    student_user.is_active = False
    db_session.commit()

    assert client.get("/api/v1/auth/me", headers=student_headers).status_code == 403
    assert (
        client.post(
            "/api/v1/auth/login",
            json={"email": "student@example.com", "password": "Password123"},
        ).status_code
        == 403
    )


def test_profile_crud_and_career_skill_catalog(
    client: TestClient, db_session: Session
) -> None:
    seeded = _seed_catalog_and_assessment(db_session)
    career: CareerPath = seeded["career"]

    reg = client.post(
        "/api/v1/auth/register",
        json={"name": "Rohan", "email": "rohan@example.com", "password": "Password123"},
    ).json()
    headers = {"Authorization": f"Bearer {reg['access_token']}"}

    # Career and skill catalog endpoints
    careers_res = client.get("/api/v1/careers")
    assert careers_res.status_code == 200
    careers = careers_res.json()
    assert len(careers) == 1
    assert careers[0]["slug"] == "sde"
    assert len(careers[0]["required_skills"]) == 2

    by_slug = client.get("/api/v1/careers/sde")
    assert by_slug.status_code == 200
    assert by_slug.json()["id"] == str(career.id)

    by_id = client.get(f"/api/v1/careers/{career.id}")
    assert by_id.status_code == 200
    assert by_id.json()["slug"] == "sde"

    assert client.get("/api/v1/careers/nonexistent-slug").status_code == 404

    skills_res = client.get("/api/v1/skills")
    assert skills_res.status_code == 200
    assert len(skills_res.json()) == 3

    # Profile GET & PUT
    me_res = client.get("/api/v1/profiles/me", headers=headers)
    assert me_res.status_code == 200
    assert me_res.json()["onboarding_completed"] is False

    update_res = client.put(
        "/api/v1/profiles/me",
        headers=headers,
        json={
            "college": "NIT Trichy",
            "degree": "B.Tech",
            "branch": "CSE",
            "academic_year": 2,
            "current_semester": 3,
            "target_career_id": str(career.id),
            "programming_experience": "intermediate",
            "available_hours_per_week": 14,
            "preferred_learning_style": "hands_on",
            "career_objectives": "Prepare for summer internships",
        },
    )
    assert update_res.status_code == 200
    updated = update_res.json()
    assert updated["college"] == "NIT Trichy"
    assert updated["current_semester"] == 3
    assert updated["target_career"]["slug"] == "sde"

    # Partial PUT works (as used by OnboardingPage step 3 completion)
    partial_res = client.put(
        "/api/v1/profiles/me",
        headers=headers,
        json={"onboarding_completed": True},
    )
    assert partial_res.status_code == 200
    assert partial_res.json()["onboarding_completed"] is True
    assert partial_res.json()["college"] == "NIT Trichy"

    # Invalid semester, bounds, year/semester mismatch, and oversized career_objectives -> 422
    for invalid_payload in [
        {"current_semester": 9},
        {"available_hours_per_week": 0},
        {"available_hours_per_week": 81},
        {"academic_year": 0},
        {"academic_year": 5},
        {"academic_year": 2, "current_semester": 1},
        {"academic_year": 1, "current_semester": 4},
        {"career_objectives": "x" * 2001},
    ]:
        assert (
            client.put(
                "/api/v1/profiles/me",
                headers=headers,
                json=invalid_payload,
            ).status_code
            == 422
        )

    # Nonexistent career -> 404
    assert (
        client.put(
            "/api/v1/profiles/me",
            headers=headers,
            json={"target_career_id": str(uuid.uuid4())},
        ).status_code
        == 404
    )


def test_assessment_delivery_grading_and_student_skills_persistence(
    client: TestClient, db_session: Session
) -> None:
    seeded = _seed_catalog_and_assessment(db_session)
    assessment: Assessment = seeded["assessment"]
    q1 = seeded["questions"]["q1"]
    q2 = seeded["questions"]["q2"]
    q3 = seeded["questions"]["q3"]
    skills = seeded["skills"]

    reg = client.post(
        "/api/v1/auth/register",
        json={"name": "Meera", "email": "meera@example.com", "password": "Password123"},
    ).json()
    headers = {"Authorization": f"Bearer {reg['access_token']}"}
    user_id = uuid.UUID(reg["user"]["id"])

    # Latest before any submission -> 404
    assert client.get("/api/v1/assessments/latest", headers=headers).status_code == 404

    # Onboarding fetch must NOT leak correct_answer_json
    onboarding_res = client.get("/api/v1/assessments/onboarding", headers=headers)
    assert onboarding_res.status_code == 200
    onboarding_data = onboarding_res.json()
    assert onboarding_data["id"] == str(assessment.id)
    assert len(onboarding_data["questions"]) == 3
    for q in onboarding_data["questions"]:
        assert "correct_answer_json" not in q

    # Submit: q1 correct (1.0/1.0), q2 partial credit (1.0/2.0), q3 self_rating 4/5 (0.8/1.0)
    # Total earned = 2.8 / 4.0 = 70.0%
    submit_res = client.post(
        f"/api/v1/assessments/{assessment.id}/submit",
        headers=headers,
        json={
            "responses": [
                {"question_id": str(q1.id), "response_json": {"selected": "b"}},
                {"question_id": str(q2.id), "response_json": {"selected": ["a"]}},
                {"question_id": str(q3.id), "response_json": {"rating": 4}},
            ]
        },
    )
    assert submit_res.status_code == 200
    result = submit_res.json()
    assert result["score_percent"] == 70.0

    by_skill = {sr["skill_id"]: sr for sr in result["skill_results"]}
    assert by_skill[str(skills["py"].id)]["proficiency_level"] == 100
    assert by_skill[str(skills["py"].id)]["assessment_status"] == "verified_quiz"
    assert by_skill[str(skills["dsa"].id)]["proficiency_level"] == 50
    assert by_skill[str(skills["dsa"].id)]["assessment_status"] == "verified_quiz"
    assert by_skill[str(skills["git"].id)]["proficiency_level"] == 80
    assert by_skill[str(skills["git"].id)]["assessment_status"] == "self_reported"

    # Verify DB persistence in AssessmentAttempt, AssessmentResponse, and StudentSkill
    attempts = db_session.scalars(
        select(AssessmentAttempt).where(AssessmentAttempt.user_id == user_id)
    ).all()
    assert len(attempts) == 1
    assert float(attempts[0].score_percent) == 70.0

    responses = db_session.scalars(
        select(AssessmentResponse).where(AssessmentResponse.attempt_id == attempts[0].id)
    ).all()
    assert len(responses) == 3

    persisted_skills = {
        ss.skill_id: ss
        for ss in db_session.scalars(
            select(StudentSkill).where(StudentSkill.user_id == user_id)
        ).all()
    }
    assert persisted_skills[skills["py"].id].proficiency_level == 100
    assert persisted_skills[skills["py"].id].assessment_status == "verified_quiz"
    assert persisted_skills[skills["py"].id].last_verified_at is not None
    assert persisted_skills[skills["dsa"].id].proficiency_level == 50
    assert persisted_skills[skills["git"].id].proficiency_level == 80
    assert persisted_skills[skills["git"].id].assessment_status == "self_reported"
    assert persisted_skills[skills["git"].id].last_verified_at is None

    # Retaking assessment updates StudentSkill cleanly (upsert)
    retake_res = client.post(
        f"/api/v1/assessments/{assessment.id}/submit",
        headers=headers,
        json={
            "responses": [
                {"question_id": str(q1.id), "response_json": {"selected": "a"}},
                {"question_id": str(q2.id), "response_json": {"selected": ["a", "b"]}},
                {"question_id": str(q3.id), "response_json": {"rating": 5}},
            ]
        },
    )
    assert retake_res.status_code == 200
    assert retake_res.json()["score_percent"] == 75.0

    # GET /assessments/latest returns the latest attempt
    latest_res = client.get("/api/v1/assessments/latest", headers=headers)
    assert latest_res.status_code == 200
    assert latest_res.json()["attempt_id"] == retake_res.json()["attempt_id"]
    assert latest_res.json()["score_percent"] == 75.0

    # Validation edge cases on assessment submit
    unknown_q = client.post(
        f"/api/v1/assessments/{assessment.id}/submit",
        headers=headers,
        json={"responses": [{"question_id": str(uuid.uuid4()), "response_json": {"selected": "a"}}]},
    )
    assert unknown_q.status_code == 400

    dup_q = client.post(
        f"/api/v1/assessments/{assessment.id}/submit",
        headers=headers,
        json={
            "responses": [
                {"question_id": str(q1.id), "response_json": {"selected": "b"}},
                {"question_id": str(q1.id), "response_json": {"selected": "a"}},
            ]
        },
    )
    assert dup_q.status_code == 400

    empty_resp = client.post(
        f"/api/v1/assessments/{assessment.id}/submit",
        headers=headers,
        json={"responses": []},
    )
    assert empty_resp.status_code == 422

    missing_assessment = client.post(
        f"/api/v1/assessments/{uuid.uuid4()}/submit",
        headers=headers,
        json={"responses": [{"question_id": str(q1.id), "response_json": {"selected": "b"}}]},
    )
    assert missing_assessment.status_code == 404


def test_seeded_demo_accounts_login_and_onboarding(
    client: TestClient, db_session: Session, monkeypatch
) -> None:
    from app.seeds.seed_runner import run_seeds

    monkeypatch.setenv("DEMO_MODE", "true")
    monkeypatch.setenv("SEED_DEMO_USERS", "true")
    get_settings.cache_clear()

    run_seeds(db_session)

    # Student demo login succeeds and has completed profile + onboarding diagnostic
    student_login = client.post(
        "/api/v1/auth/login",
        json={"email": "student.demo@pathpilot.dev", "password": "DemoStudent@2026"},
    )
    assert student_login.status_code == 200
    student_data = student_login.json()
    assert student_data["user"]["role"] == "student"

    student_headers = {"Authorization": f"Bearer {student_data['access_token']}"}
    profile_res = client.get("/api/v1/profiles/me", headers=student_headers)
    assert profile_res.status_code == 200
    assert profile_res.json()["onboarding_completed"] is True

    onboarding_res = client.get("/api/v1/assessments/onboarding", headers=student_headers)
    assert onboarding_res.status_code == 200
    assert len(onboarding_res.json()["questions"]) >= 15

    # Admin demo login succeeds with admin role
    admin_login = client.post(
        "/api/v1/auth/login",
        json={"email": "admin.demo@pathpilot.dev", "password": "DemoAdmin@2026"},
    )
    assert admin_login.status_code == 200
    assert admin_login.json()["user"]["role"] == "admin"
