"""Integration tests for Phase 4 career prep modules (resources, projects, DSA, opportunities, placements)."""

from collections.abc import Generator
from decimal import Decimal
import uuid

from fastapi import APIRouter, FastAPI
from fastapi.testclient import TestClient
import pytest
from sqlalchemy.orm import Session

from app.api.v1 import dsa, opportunities, placements, projects, resources
from app.core.database import get_db
from app.core.exceptions import register_exception_handlers
from app.core.security import create_access_token, hash_password
from app.models.assessment import StudentSkill
from app.models.base import utc_now
from app.models.career_prep import (
    CompanyProfile,
    DsaProblem,
    DsaTopic,
    Opportunity,
)
from app.models.resources import LearningResource, Project, ProjectSkill
from app.models.taxonomy import CareerPath, CareerSkill, Skill
from app.models.user import StudentProfile, User


@pytest.fixture()
def phase4_client(db_session: Session) -> Generator[TestClient, None, None]:
    """Isolated FastAPI app mounting the 5 Phase 4 routers directly (independent of router.py)."""
    app = FastAPI(title="Phase 4 Test App")
    register_exception_handlers(app)

    v1 = APIRouter(prefix="/api/v1")
    v1.include_router(resources.router)
    v1.include_router(projects.router)
    v1.include_router(dsa.router)
    v1.include_router(opportunities.router)
    v1.include_router(placements.router)
    app.include_router(v1)

    def _override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


def _create_student(
    db: Session,
    *,
    email: str,
    experience: str = "beginner",
    semester: int = 3,
    target_career_id: uuid.UUID | None = None,
) -> tuple[User, dict[str, str]]:
    user = User(
        name="Test Student",
        email=email,
        password_hash=hash_password("StrongPass@2026"),
        role="student",
        is_active=True,
    )
    db.add(user)
    db.flush()

    profile = StudentProfile(
        user_id=user.id,
        college="Test Institute",
        degree="B.Tech",
        branch="CSE",
        academic_year=2,
        current_semester=semester,
        target_career_id=target_career_id,
        programming_experience=experience,
        available_hours_per_week=12,
        preferred_learning_style="hands_on",
        career_objectives="Prepare for internships",
        onboarding_completed=True,
    )
    db.add(profile)
    db.commit()

    token = create_access_token(user.id, user.role)
    return user, {"Authorization": f"Bearer {token}"}


def _seed_phase4_data(db: Session) -> dict:
    now = utc_now()

    skill_py = Skill(
        slug="python",
        name="Python",
        category="programming",
        description="Python programming",
    )
    skill_dp = Skill(
        slug="dynamic-programming",
        name="Dynamic Programming",
        category="dsa",
        description="DP techniques",
    )
    skill_sql = Skill(
        slug="sql-dbms",
        name="SQL & DBMS",
        category="core_cs",
        description="Relational databases",
    )
    db.add_all([skill_py, skill_dp, skill_sql])
    db.flush()

    career_sde = CareerPath(
        slug="sde",
        name="Software Development Engineer",
        description="SDE track",
        typical_roles=["SDE-1"],
        is_active=True,
    )
    career_data = CareerPath(
        slug="data-analyst",
        name="Data Analyst",
        description="Analytics track",
        typical_roles=["Data Analyst"],
        is_active=True,
    )
    db.add_all([career_sde, career_data])
    db.flush()

    db.add_all(
        [
            CareerSkill(
                career_id=career_sde.id,
                skill_id=skill_py.id,
                required_level=75,
                priority_weight=Decimal("0.600"),
                is_mandatory=True,
            ),
            CareerSkill(
                career_id=career_sde.id,
                skill_id=skill_dp.id,
                required_level=70,
                priority_weight=Decimal("0.400"),
                is_mandatory=True,
            ),
        ]
    )

    res_adv = LearningResource(
        skill_id=skill_dp.id,
        title="Advanced DP Optimization Guide",
        resource_type="article",
        url="https://example.com/adv-dp",
        provider_name="AlgoDocs",
        difficulty_level="advanced",
        is_free=True,
        last_checked_at=now,
        is_active=True,
    )
    res_inter = LearningResource(
        skill_id=skill_sql.id,
        title="SQL Query Tuning Workshop",
        resource_type="practice",
        url="https://example.com/sql-tuning",
        provider_name="HackerRank",
        difficulty_level="intermediate",
        is_free=True,
        last_checked_at=now,
        is_active=True,
    )
    res_beg = LearningResource(
        skill_id=skill_py.id,
        title="Official Python 3 Beginner Tutorial",
        resource_type="documentation",
        url="https://docs.python.org/3/tutorial/",
        provider_name="Python Docs",
        difficulty_level="beginner",
        is_free=True,
        last_checked_at=now,
        is_active=True,
    )
    res_inactive = LearningResource(
        skill_id=skill_py.id,
        title="Deprecated Python 2 Guide",
        resource_type="book",
        url="https://example.com/py2",
        provider_name="OldDocs",
        difficulty_level="beginner",
        is_free=True,
        last_checked_at=now,
        is_active=False,
    )
    db.add_all([res_adv, res_inter, res_beg, res_inactive])
    db.flush()

    proj_beg = Project(
        title="CLI Habit Tracker",
        description="Beginner Python CLI app",
        difficulty="beginner",
        category="CLI",
        technology_stack=["Python", "pytest"],
        expected_outcome="Tested CLI repo",
        learning_objectives=["Clean CLI", "Unit tests"],
        career_id=career_sde.id,
    )
    proj_adv = Project(
        title="Distributed Analytics Pipeline",
        description="Advanced SQL + Python pipeline",
        difficulty="advanced",
        category="Data",
        technology_stack=["Python", "PostgreSQL"],
        expected_outcome="Scalable analytics service",
        learning_objectives=["Query optimization", "Batch ETL"],
        career_id=career_data.id,
    )
    db.add_all([proj_beg, proj_adv])
    db.flush()

    db.add_all(
        [
            ProjectSkill(project_id=proj_beg.id, skill_id=skill_py.id),
            ProjectSkill(project_id=proj_adv.id, skill_id=skill_py.id),
            ProjectSkill(project_id=proj_adv.id, skill_id=skill_sql.id),
        ]
    )

    topic1 = DsaTopic(
        slug="arrays-hashing",
        name="Arrays & Hashing",
        order_index=1,
        prerequisite_topic_id=None,
        practice_guide_url="https://leetcode.com/explore/learn/card/array-and-string/",
    )
    db.add(topic1)
    db.flush()

    topic2 = DsaTopic(
        slug="two-pointers",
        name="Two Pointers",
        order_index=2,
        prerequisite_topic_id=topic1.id,
        practice_guide_url="https://example.com/two-pointers",
    )
    db.add(topic2)
    db.flush()

    prob1 = DsaProblem(
        topic_id=topic1.id,
        title="Two Sum",
        difficulty="easy",
        platform_name="LeetCode",
        external_url="https://leetcode.com/problems/two-sum/",
        is_core_sheet=True,
    )
    prob2 = DsaProblem(
        topic_id=topic1.id,
        title="Group Anagrams",
        difficulty="medium",
        platform_name="LeetCode",
        external_url="https://leetcode.com/problems/group-anagrams/",
        is_core_sheet=True,
    )
    prob3 = DsaProblem(
        topic_id=topic2.id,
        title="Valid Palindrome",
        difficulty="easy",
        platform_name="LeetCode",
        external_url="https://leetcode.com/problems/valid-palindrome/",
        is_core_sheet=True,
    )
    db.add_all([prob1, prob2, prob3])
    db.flush()

    opp_internal = Opportunity(
        opportunity_type="internship_guide",
        title="Year 2 SWE Internship Guide",
        description="Structured internship prep",
        target_semester_min=3,
        required_skill_ids=[str(skill_py.id), str(skill_sql.id)],
        checklist_json=[
            {"id": "step-1", "label": "Publish 2 GitHub projects"},
            {"id": "step-2", "label": "Prepare 1-page resume"},
        ],
        external_url=None,
        is_external=False,
        last_verified_at=now,
    )
    opp_external = Opportunity(
        opportunity_type="external_listing",
        title="MLH Hackathon Season Directory",
        description="External hackathon directory",
        target_semester_min=5,
        required_skill_ids=[str(skill_py.id)],
        checklist_json=[{"id": "mlh-1", "label": "Register team"}],
        external_url="https://mlh.io/seasons/2026/events",
        is_external=True,
        last_verified_at=now,
    )
    db.add_all([opp_internal, opp_external])
    db.flush()

    company_google = CompanyProfile(
        slug="google",
        name="Google",
        role_focus="Software Engineer (SWE Intern & New Grad)",
        eligibility_summary="CS/IT and allied engineering students",
        hiring_stages_json=[
            {"stage": 1, "name": "Online Assessment", "details": "2 algorithmic coding questions"},
            {"stage": 2, "name": "Technical Coding Rounds", "details": "Graphs, trees, DP"},
        ],
        frequent_topics=["Graphs", "Trees", "Dynamic Programming"],
        source_attribution="Google Careers public hiring guides",
        data_confidence="approximate_subject_to_change",
        last_verified_at=now,
    )
    company_tcs = CompanyProfile(
        slug="tcs-prime-digital",
        name="TCS Prime / Digital",
        role_focus="Software Developer via NQT",
        eligibility_summary="Final-year engineering students meeting NQT criteria",
        hiring_stages_json=[
            {"stage": 1, "name": "TCS NQT", "details": "Aptitude + 2 coding questions"},
        ],
        frequent_topics=["Aptitude", "SQL", "Arrays & Strings"],
        source_attribution="TCS NextStep public guidelines",
        data_confidence="sourced",
        last_verified_at=now,
    )
    db.add_all([company_google, company_tcs])
    db.commit()

    return {
        "skills": {"py": skill_py, "dp": skill_dp, "sql": skill_sql},
        "careers": {"sde": career_sde, "data": career_data},
        "resources": {"beg": res_beg, "inter": res_inter, "adv": res_adv},
        "projects": {"beg": proj_beg, "adv": proj_adv},
        "dsa": {"topic1": topic1, "topic2": topic2, "prob1": prob1, "prob2": prob2, "prob3": prob3},
        "opportunities": {"internal": opp_internal, "external": opp_external},
        "companies": {"google": company_google, "tcs": company_tcs},
    }


def test_resources_beginner_ordering_recommendations_and_filters(
    phase4_client: TestClient, db_session: Session
) -> None:
    seeded = _seed_phase4_data(db_session)
    user, headers = _create_student(
        db_session,
        email="beg@pathpilot.dev",
        experience="beginner",
        target_career_id=seeded["careers"]["sde"].id,
    )
    db_session.add(
        StudentSkill(
            user_id=user.id,
            skill_id=seeded["skills"]["py"].id,
            proficiency_level=30,
            assessment_status="self_reported",
        )
    )
    db_session.commit()

    # Unauthenticated access rejected
    assert phase4_client.get("/api/v1/resources").status_code == 401

    resp = phase4_client.get("/api/v1/resources", headers=headers)
    assert resp.status_code == 200
    items = resp.json()
    assert len(items) == 3  # Inactive resource excluded
    assert [item["difficulty_level"] for item in items] == ["beginner", "intermediate", "advanced"]
    assert items[0]["title"] == "Official Python 3 Beginner Tutorial"
    assert items[0]["recommended_for_student"] is True
    assert items[-1]["recommended_for_student"] is False

    # Query filters: skill_id, difficulty, resource_type, q
    by_skill = phase4_client.get(
        f"/api/v1/resources?skill_id={seeded['skills']['sql'].id}", headers=headers
    )
    assert by_skill.status_code == 200
    assert [i["title"] for i in by_skill.json()] == ["SQL Query Tuning Workshop"]

    by_type = phase4_client.get("/api/v1/resources?resource_type=documentation", headers=headers)
    assert by_type.status_code == 200
    assert len(by_type.json()) == 1

    by_diff = phase4_client.get("/api/v1/resources?difficulty=advanced", headers=headers)
    assert by_diff.status_code == 200
    assert [i["difficulty_level"] for i in by_diff.json()] == ["advanced"]

    by_q = phase4_client.get("/api/v1/resources?q=hackerrank", headers=headers)
    assert by_q.status_code == 200
    assert [i["provider_name"] for i in by_q.json()] == ["HackerRank"]

    # Advanced student sees advanced resource recommended and prioritized
    _, adv_headers = _create_student(
        db_session,
        email="adv@pathpilot.dev",
        experience="advanced",
        target_career_id=seeded["careers"]["sde"].id,
    )
    adv_resp = phase4_client.get("/api/v1/resources", headers=adv_headers)
    assert adv_resp.status_code == 200
    adv_items = adv_resp.json()
    assert adv_items[0]["difficulty_level"] == "advanced"
    assert adv_items[0]["recommended_for_student"] is True


def test_projects_filters_skill_readiness_and_status_lifecycle(
    phase4_client: TestClient, db_session: Session
) -> None:
    seeded = _seed_phase4_data(db_session)
    user, headers = _create_student(
        db_session,
        email="proj@pathpilot.dev",
        experience="beginner",
        target_career_id=seeded["careers"]["sde"].id,
    )
    db_session.add(
        StudentSkill(
            user_id=user.id,
            skill_id=seeded["skills"]["py"].id,
            proficiency_level=70,
            assessment_status="verified_quiz",
        )
    )
    db_session.commit()

    resp = phase4_client.get("/api/v1/projects", headers=headers)
    assert resp.status_code == 200
    items = resp.json()
    assert len(items) == 2

    beg_proj = next(p for p in items if p["title"] == "CLI Habit Tracker")
    adv_proj = next(p for p in items if p["title"] == "Distributed Analytics Pipeline")
    assert beg_proj["all_skills_met"] is True
    assert beg_proj["missing_skill_names"] == []
    assert beg_proj["status"] is None

    assert adv_proj["all_skills_met"] is False
    assert adv_proj["missing_skill_names"] == ["SQL & DBMS"]

    # Filter by career_id and difficulty
    by_career = phase4_client.get(
        f"/api/v1/projects?career_id={seeded['careers']['sde'].id}&difficulty=beginner",
        headers=headers,
    )
    assert by_career.status_code == 200
    assert [p["title"] for p in by_career.json()] == ["CLI Habit Tracker"]

    # Initially no projects in 'planned' status
    empty_status = phase4_client.get("/api/v1/projects?status=planned", headers=headers)
    assert empty_status.status_code == 200
    assert empty_status.json() == []

    # PATCH planned -> in_progress -> completed
    proj_id = seeded["projects"]["beg"].id
    patch1 = phase4_client.patch(
        f"/api/v1/projects/{proj_id}/status",
        json={
            "status": "in_progress",
            "repo_url": "https://github.com/student/cli-habit",
            "notes": "Working on pytest suite",
        },
        headers=headers,
    )
    assert patch1.status_code == 200
    p1_data = patch1.json()
    assert p1_data["id"] == str(proj_id)
    assert p1_data["status"] == "in_progress"
    assert p1_data["repo_url"] == "https://github.com/student/cli-habit"
    assert p1_data["notes"] == "Working on pytest suite"
    assert p1_data["all_skills_met"] is True

    # Update status to completed without resending repo_url -> repo_url preserved
    patch2 = phase4_client.patch(
        f"/api/v1/projects/{proj_id}/status",
        json={"status": "completed"},
        headers=headers,
    )
    assert patch2.status_code == 200
    assert patch2.json()["status"] == "completed"
    assert patch2.json()["repo_url"] == "https://github.com/student/cli-habit"

    filtered_completed = phase4_client.get("/api/v1/projects?status=completed", headers=headers)
    assert [p["id"] for p in filtered_completed.json()] == [str(proj_id)]

    # 404 & 422 checks
    assert (
        phase4_client.patch(
            f"/api/v1/projects/{uuid.uuid4()}/status",
            json={"status": "planned"},
            headers=headers,
        ).status_code
        == 404
    )
    assert (
        phase4_client.patch(
            f"/api/v1/projects/{proj_id}/status",
            json={"status": "invalid_status"},
            headers=headers,
        ).status_code
        == 422
    )


def test_dsa_topics_ordered_prerequisites_and_problem_status(
    phase4_client: TestClient, db_session: Session
) -> None:
    seeded = _seed_phase4_data(db_session)
    _, headers = _create_student(db_session, email="dsa@pathpilot.dev")

    resp = phase4_client.get("/api/v1/dsa/topics", headers=headers)
    assert resp.status_code == 200
    topics = resp.json()
    assert [t["slug"] for t in topics] == ["arrays-hashing", "two-pointers"]

    t1, t2 = topics
    assert t1["prerequisite_met"] is True
    assert t1["solved_count"] == 0
    assert t1["total_count"] == 2
    assert t2["prerequisite_met"] is False
    assert t2["prerequisite_topic_name"] == "Arrays & Hashing"
    assert [p["status"] for p in t1["problems"]] == ["todo", "todo"]

    # Solve 1 of 2 problems in Arrays & Hashing (>= 50% threshold unlocks Two Pointers)
    prob1_id = seeded["dsa"]["prob1"].id
    patch1 = phase4_client.patch(
        f"/api/v1/dsa/problems/{prob1_id}/status",
        json={"status": "solved", "notes": "Used hashmap O(n)"},
        headers=headers,
    )
    assert patch1.status_code == 200
    assert patch1.json()["status"] == "solved"
    assert patch1.json()["solved_at"] is not None
    assert patch1.json()["topic_solved_count"] == 1
    assert patch1.json()["topic_total_count"] == 2

    topics_after = phase4_client.get("/api/v1/dsa/topics", headers=headers).json()
    assert topics_after[0]["solved_count"] == 1
    assert topics_after[1]["prerequisite_met"] is True

    # Mark second problem as revisit, then reset first problem to todo
    prob2_id = seeded["dsa"]["prob2"].id
    patch2 = phase4_client.patch(
        f"/api/v1/dsa/problems/{prob2_id}/status",
        json={"status": "revisit", "notes": "Review tuple key optimization"},
        headers=headers,
    )
    assert patch2.status_code == 200
    assert patch2.json()["status"] == "revisit"

    patch_reset = phase4_client.patch(
        f"/api/v1/dsa/problems/{prob1_id}/status",
        json={"status": "todo"},
        headers=headers,
    )
    assert patch_reset.status_code == 200
    assert patch_reset.json()["solved_at"] is None
    assert patch_reset.json()["topic_solved_count"] == 0

    topics_reset = phase4_client.get("/api/v1/dsa/topics", headers=headers).json()
    assert topics_reset[0]["revisit_count"] == 1
    assert topics_reset[1]["prerequisite_met"] is False

    assert (
        phase4_client.patch(
            f"/api/v1/dsa/problems/{uuid.uuid4()}/status",
            json={"status": "solved"},
            headers=headers,
        ).status_code
        == 404
    )


def test_opportunities_filter_external_badges_and_checklist_progress(
    phase4_client: TestClient, db_session: Session
) -> None:
    seeded = _seed_phase4_data(db_session)
    user, headers = _create_student(
        db_session,
        email="opp@pathpilot.dev",
        semester=3,
    )
    db_session.add(
        StudentSkill(
            user_id=user.id,
            skill_id=seeded["skills"]["py"].id,
            proficiency_level=65,
            assessment_status="verified_quiz",
        )
    )
    db_session.commit()

    resp = phase4_client.get("/api/v1/opportunities", headers=headers)
    assert resp.status_code == 200
    items = resp.json()
    assert len(items) == 2

    internal = next(o for o in items if not o["is_external"])
    external = next(o for o in items if o["is_external"])
    assert internal["meets_semester_target"] is True
    assert external["meets_semester_target"] is False
    assert external["external_url"] == "https://mlh.io/seasons/2026/events"

    req_map = {s["skill_slug"]: s["is_met"] for s in internal["required_skills"]}
    assert req_map == {"python": True, "sql-dbms": False}
    assert internal["required_skill_names"] == ["Python", "SQL & DBMS"]

    # Filter by opportunity_type
    filtered = phase4_client.get(
        "/api/v1/opportunities?opportunity_type=external_listing", headers=headers
    )
    assert filtered.status_code == 200
    assert len(filtered.json()) == 1
    assert filtered.json()[0]["is_external"] is True

    # Progress & checklist persistence
    opp_id = seeded["opportunities"]["internal"].id
    p1 = phase4_client.patch(
        f"/api/v1/opportunities/{opp_id}/progress",
        json={"status": "preparing", "checklist_state": {"step-1": True}},
        headers=headers,
    )
    assert p1.status_code == 200
    assert p1.json()["status"] == "preparing"
    assert p1.json()["checklist_state"] == {"step-1": True}

    # Incremental checklist merge + status update
    p2 = phase4_client.patch(
        f"/api/v1/opportunities/{opp_id}/progress",
        json={"status": "applied", "checklist_state": {"step-2": True}},
        headers=headers,
    )
    assert p2.status_code == 200
    assert p2.json()["status"] == "applied"
    assert p2.json()["checklist_state"] == {"step-1": True, "step-2": True}

    # Explicit empty dict clears checklist state
    p3 = phase4_client.patch(
        f"/api/v1/opportunities/{opp_id}/progress",
        json={"checklist_state": {}},
        headers=headers,
    )
    assert p3.status_code == 200
    assert p3.json()["status"] == "applied"
    assert p3.json()["checklist_state"] == {}

    # Another student's progress remains isolated
    _, other_headers = _create_student(db_session, email="opp2@pathpilot.dev", semester=2)
    other_items = phase4_client.get("/api/v1/opportunities", headers=other_headers).json()
    other_internal = next(o for o in other_items if o["id"] == str(opp_id))
    assert other_internal["status"] is None
    assert other_internal["checklist_state"] == {}

    assert (
        phase4_client.patch(
            f"/api/v1/opportunities/{uuid.uuid4()}/progress",
            json={"status": "saved"},
            headers=headers,
        ).status_code
        == 404
    )


def test_placements_companies_disclaimers_and_prep_tracking(
    phase4_client: TestClient, db_session: Session
) -> None:
    seeded = _seed_phase4_data(db_session)
    _, headers = _create_student(db_session, email="place@pathpilot.dev")

    resp = phase4_client.get("/api/v1/placements/companies", headers=headers)
    assert resp.status_code == 200
    companies = resp.json()
    assert len(companies) == 2

    google = next(c for c in companies if c["slug"] == "google")
    assert google["source_attribution"] == "Google Careers public hiring guides"
    assert google["data_confidence"] == "approximate_subject_to_change"
    assert google["last_verified_at"] is not None
    assert len(google["hiring_stages_json"]) == 2
    assert google["readiness_status"] == "exploring"

    # Search filter
    filtered = phase4_client.get("/api/v1/placements/companies?q=tcs", headers=headers)
    assert filtered.status_code == 200
    assert [c["slug"] for c in filtered.json()] == ["tcs-prime-digital"]

    # Update readiness and checklist
    company_id = seeded["companies"]["google"].id
    prep1 = phase4_client.patch(
        f"/api/v1/placements/companies/{company_id}/prep",
        json={
            "readiness_status": "preparing",
            "checklist_state": {"aptitude": True, "coding": True},
        },
        headers=headers,
    )
    assert prep1.status_code == 200
    assert prep1.json()["readiness_status"] == "preparing"
    assert prep1.json()["checklist_state"] == {"aptitude": True, "coding": True}

    prep2 = phase4_client.patch(
        f"/api/v1/placements/companies/{company_id}/prep",
        json={"readiness_status": "ready", "checklist_state": {"hr": True}},
        headers=headers,
    )
    assert prep2.status_code == 200
    assert prep2.json()["readiness_status"] == "ready"
    assert prep2.json()["checklist_state"] == {"aptitude": True, "coding": True, "hr": True}

    # Reflected in GET
    after_companies = phase4_client.get("/api/v1/placements/companies", headers=headers).json()
    google_after = next(c for c in after_companies if c["slug"] == "google")
    assert google_after["readiness_status"] == "ready"
    assert google_after["checklist_state"] == {"aptitude": True, "coding": True, "hr": True}

    # 404 & 422 checks
    assert (
        phase4_client.patch(
            f"/api/v1/placements/companies/{uuid.uuid4()}/prep",
            json={"readiness_status": "ready"},
            headers=headers,
        ).status_code
        == 404
    )
    assert (
        phase4_client.patch(
            f"/api/v1/placements/companies/{company_id}/prep",
            json={"readiness_status": "guaranteed_offer"},
            headers=headers,
        ).status_code
        == 422
    )
