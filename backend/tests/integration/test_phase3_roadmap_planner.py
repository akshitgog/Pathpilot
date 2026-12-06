"""Integration tests for Phase 3 skill analysis, roadmap, weekly planner, and dashboard."""

from decimal import Decimal
import uuid

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.assessment import StudentSkill
from app.models.mentor import RecommendationLog
from app.models.roadmap import Roadmap, TaskPrerequisite, TaskTemplate
from app.models.taxonomy import CareerPath, CareerSkill, Skill, SkillPrerequisite
from app.seeds.seed_runner import run_seeds


def _setup_phase3_fixture(db: Session) -> dict:
    s_fund = Skill(slug="prog-fund", name="Programming Fundamentals", category="programming")
    s_dsa = Skill(slug="arrays", name="Arrays & Strings", category="dsa")
    s_dp = Skill(slug="dp", name="Dynamic Programming", category="dsa")
    db.add_all([s_fund, s_dsa, s_dp])
    db.flush()

    db.add(SkillPrerequisite(skill_id=s_dsa.id, prerequisite_skill_id=s_fund.id))
    db.add(SkillPrerequisite(skill_id=s_dp.id, prerequisite_skill_id=s_dsa.id))

    career = CareerPath(
        slug="sde-test",
        name="Software Development Engineer",
        description="SDE track",
        typical_roles=["SDE-1"],
        is_active=True,
    )
    db.add(career)
    db.flush()

    db.add_all(
        [
            CareerSkill(
                career_id=career.id,
                skill_id=s_fund.id,
                required_level=70,
                priority_weight=Decimal("0.400"),
                is_mandatory=True,
            ),
            CareerSkill(
                career_id=career.id,
                skill_id=s_dsa.id,
                required_level=80,
                priority_weight=Decimal("0.400"),
                is_mandatory=True,
            ),
            CareerSkill(
                career_id=career.id,
                skill_id=s_dp.id,
                required_level=75,
                priority_weight=Decimal("0.200"),
                is_mandatory=False,
            ),
        ]
    )

    t1 = TaskTemplate(
        slug="t-fund",
        title="Master Programming Basics",
        description="Loops, functions, recursion",
        primary_skill_id=s_fund.id,
        category="fundamentals",
        difficulty="beginner",
        recommended_semester_min=1,
        recommended_semester_max=2,
        estimated_hours=6,
        is_active=True,
    )
    t2 = TaskTemplate(
        slug="t-arrays",
        title="Solve Arrays & Strings",
        description="Two pointers and sliding window",
        primary_skill_id=s_dsa.id,
        category="dsa",
        difficulty="intermediate",
        recommended_semester_min=2,
        recommended_semester_max=4,
        estimated_hours=8,
        is_active=True,
    )
    t3 = TaskTemplate(
        slug="t-dp",
        title="Practice Dynamic Programming",
        description="Memoization and tabulation",
        primary_skill_id=s_dp.id,
        category="dsa",
        difficulty="advanced",
        recommended_semester_min=4,
        recommended_semester_max=6,
        estimated_hours=10,
        is_active=True,
    )
    db.add_all([t1, t2, t3])
    db.flush()

    db.add_all(
        [
            TaskPrerequisite(task_template_id=t2.id, prerequisite_template_id=t1.id),
            TaskPrerequisite(task_template_id=t3.id, prerequisite_template_id=t2.id),
        ]
    )
    db.commit()

    return {
        "career": career,
        "skills": {"fund": s_fund, "dsa": s_dsa, "dp": s_dp},
        "templates": {"t1": t1, "t2": t2, "t3": t3},
    }


def _register_and_set_career(
    client: TestClient,
    career_id: uuid.UUID,
    *,
    semester: int = 2,
    hours: int = 10,
) -> tuple[dict[str, str], uuid.UUID]:
    email = f"student-{uuid.uuid4().hex[:8]}@example.com"
    reg = client.post(
        "/api/v1/auth/register",
        json={"name": "Phase3 Student", "email": email, "password": "Password123"},
    ).json()
    headers = {"Authorization": f"Bearer {reg['access_token']}"}
    user_id = uuid.UUID(reg["user"]["id"])

    put_res = client.put(
        "/api/v1/profiles/me",
        headers=headers,
        json={
            "college": "IIIT Hyderabad",
            "branch": "CSE",
            "academic_year": ((semester - 1) // 2) + 1,
            "current_semester": semester,
            "target_career_id": str(career_id),
            "available_hours_per_week": hours,
            "onboarding_completed": True,
        },
    )
    assert put_res.status_code == 200
    return headers, user_id


def test_skill_analysis_distinguishes_not_assessed_from_zero(
    client: TestClient, db_session: Session
) -> None:
    seeded = _setup_phase3_fixture(db_session)
    career = seeded["career"]
    skills = seeded["skills"]

    headers, user_id = _register_and_set_career(client, career.id)

    # Record verified 0% for Programming Fundamentals, self_reported 60% for Arrays,
    # and leave Dynamic Programming completely unassessed (no row).
    db_session.add_all(
        [
            StudentSkill(
                user_id=user_id,
                skill_id=skills["fund"].id,
                proficiency_level=0,
                assessment_status="verified_quiz",
            ),
            StudentSkill(
                user_id=user_id,
                skill_id=skills["dsa"].id,
                proficiency_level=60,
                assessment_status="self_reported",
            ),
        ]
    )
    db_session.commit()

    res = client.get("/api/v1/skills/analysis", headers=headers)
    assert res.status_code == 200
    data = res.json()

    assert data["career_id"] == str(career.id)
    assert data["total_required_skills"] == 3
    assert data["assessed_skills_count"] == 2
    assert data["not_assessed_skills_count"] == 1

    by_slug = {item["skill_slug"]: item for item in data["skills"]}
    assert by_slug["prog-fund"]["current_level"] == 0
    assert by_slug["prog-fund"]["assessment_status"] == "verified_quiz"
    assert by_slug["prog-fund"]["needs_assessment"] is False
    assert by_slug["prog-fund"]["priority_bucket"] == "critical_gap"

    assert by_slug["arrays"]["current_level"] == 60
    assert by_slug["arrays"]["prerequisites_met"] is False
    assert "Programming Fundamentals" in by_slug["arrays"]["missing_prerequisites"]

    assert by_slug["dp"]["current_level"] is None
    assert by_slug["dp"]["assessment_status"] == "not_assessed"
    assert by_slug["dp"]["needs_assessment"] is True


def test_roadmap_generation_unlocking_and_non_mutation_of_verified_skills(
    client: TestClient, db_session: Session
) -> None:
    seeded = _setup_phase3_fixture(db_session)
    career = seeded["career"]
    skills = seeded["skills"]

    headers, user_id = _register_and_set_career(client, career.id, semester=2, hours=10)

    db_session.add(
        StudentSkill(
            user_id=user_id,
            skill_id=skills["fund"].id,
            proficiency_level=20,
            assessment_status="verified_quiz",
        )
    )
    db_session.commit()

    # First GET /roadmaps/current auto-generates v1
    current_res = client.get("/api/v1/roadmaps/current", headers=headers)
    assert current_res.status_code == 200
    roadmap = current_res.json()
    assert roadmap["version"] == 1
    assert roadmap["status"] == "active"
    assert roadmap["total_tasks"] == 3
    assert len(roadmap["semesters"]) == 8

    tasks_by_title = {t["title"]: t for t in roadmap["tasks"]}
    t1 = tasks_by_title["Master Programming Basics"]
    t2 = tasks_by_title["Solve Arrays & Strings"]
    t3 = tasks_by_title["Practice Dynamic Programming"]

    assert t1["is_unlocked"] is True
    assert t2["is_unlocked"] is False
    assert t3["is_unlocked"] is False
    assert t1["explanation"]["what_to_do"]
    assert t1["explanation"]["why_recommended"]

    # Complete t1 -> unlocks t2 (not t3 yet) and MUST NOT mutate verified StudentSkill
    prog_res = client.patch(
        f"/api/v1/roadmaps/tasks/{t1['id']}/progress",
        headers=headers,
        json={"status": "completed", "logged_hours": 6, "notes": "Finished exercises"},
    )
    assert prog_res.status_code == 200
    prog_data = prog_res.json()
    assert prog_data["task"]["status"] == "completed"
    assert prog_data["task"]["logged_hours"] == 6.0
    assert t2["id"] in prog_data["unlocked_task_ids"]
    assert t3["id"] not in prog_data["unlocked_task_ids"]
    assert prog_data["overall_progress_percent"] > 0

    # Verify StudentSkill proficiency was NOT auto-upgraded on task completion
    fund_skill = db_session.scalar(
        select(StudentSkill).where(
            StudentSkill.user_id == user_id,
            StudentSkill.skill_id == skills["fund"].id,
        )
    )
    assert fund_skill is not None
    assert fund_skill.proficiency_level == 20
    assert fund_skill.assessment_status == "verified_quiz"

    # RecommendationLog recorded task_completed
    logs = db_session.scalars(
        select(RecommendationLog).where(
            RecommendationLog.user_id == user_id,
            RecommendationLog.trigger_event == "task_completed",
        )
    ).all()
    assert len(logs) == 1

    # Manual regeneration creates v2, archives v1, and preserves completed t1
    regen_res = client.post(
        "/api/v1/roadmaps/generate",
        headers=headers,
        json={"generation_reason": "manual_regeneration"},
    )
    assert regen_res.status_code == 200
    v2 = regen_res.json()
    assert v2["version"] == 2
    v2_by_title = {t["title"]: t for t in v2["tasks"]}
    assert v2_by_title["Master Programming Basics"]["status"] == "completed"
    assert v2_by_title["Solve Arrays & Strings"]["is_unlocked"] is True

    archived_v1 = db_session.scalar(
        select(Roadmap).where(Roadmap.user_id == user_id, Roadmap.version == 1)
    )
    assert archived_v1 is not None
    assert archived_v1.status == "archived"


def test_weekly_planner_and_dashboard_end_to_end(
    client: TestClient, db_session: Session, monkeypatch
) -> None:
    monkeypatch.setenv("DEMO_MODE", "true")
    monkeypatch.setenv("SEED_DEMO_USERS", "true")
    get_settings.cache_clear()

    run_seeds(db_session)

    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "student.demo@pathpilot.dev", "password": "DemoStudent@2026"},
    )
    assert login_res.status_code == 200
    headers = {"Authorization": f"Bearer {login_res.json()['access_token']}"}

    # Dashboard auto-creates roadmap & weekly plan cleanly on first load
    dash_res = client.get("/api/v1/dashboard", headers=headers)
    assert dash_res.status_code == 200
    dash = dash_res.json()
    assert dash["roadmap_id"] is not None
    assert dash["total_tasks_count"] >= 40
    assert len(dash["semester_summaries"]) == 8
    assert len(dash["next_actions"]) > 0
    assert dash["weekly_plan"] is not None

    # Weekly planner endpoints
    plan_res = client.get("/api/v1/planner/weekly", headers=headers)
    assert plan_res.status_code == 200
    plan = plan_res.json()
    assert plan["budget_hours"] == 14
    assert len(plan["items"]) > 0

    first_item = plan["items"][0]
    patch_res = client.patch(
        f"/api/v1/planner/weekly/items/{first_item['id']}",
        headers=headers,
        json={"is_done": True, "day_slot": "sat", "allocated_hours": 2.5},
    )
    assert patch_res.status_code == 200
    patched = patch_res.json()
    assert patched["is_done"] is True
    assert patched["day_slot"] == "sat"
    assert patched["allocated_hours"] == 2.5

    # Explicit regenerate twice refreshes the current week's plan and returns non-empty items
    regen_plan = client.post("/api/v1/planner/weekly/generate", headers=headers)
    assert regen_plan.status_code == 200
    assert regen_plan.json()["id"] == plan["id"]
    assert len(regen_plan.json()["items"]) > 0

    regen_plan_2 = client.post("/api/v1/planner/weekly/generate", headers=headers)
    assert regen_plan_2.status_code == 200
    assert regen_plan_2.json()["id"] == plan["id"]
    assert len(regen_plan_2.json()["items"]) > 0


def test_roadmap_and_planner_errors_archived_and_cross_user_isolation(
    client: TestClient, db_session: Session
) -> None:
    seeded = _setup_phase3_fixture(db_session)
    career = seeded["career"]

    # Student without target_career_id cannot generate a roadmap -> 400
    no_career_reg = client.post(
        "/api/v1/auth/register",
        json={
            "name": "No Career Student",
            "email": "nocareer@example.com",
            "password": "Password123",
        },
    ).json()
    no_career_headers = {"Authorization": f"Bearer {no_career_reg['access_token']}"}
    gen_no_career = client.post(
        "/api/v1/roadmaps/generate",
        headers=no_career_headers,
        json={"generation_reason": "manual_regeneration"},
    )
    assert gen_no_career.status_code == 400

    # Student A generates v1, then regenerates v2 (archiving v1)
    headers_a, _ = _register_and_set_career(client, career.id, semester=2, hours=10)
    v1_res = client.get("/api/v1/roadmaps/current", headers=headers_a)
    assert v1_res.status_code == 200
    v1_task_id = v1_res.json()["tasks"][0]["id"]

    plan_a_res = client.get("/api/v1/planner/weekly", headers=headers_a)
    assert plan_a_res.status_code == 200
    plan_a_item_id = plan_a_res.json()["items"][0]["id"]

    v2_res = client.post(
        "/api/v1/roadmaps/generate",
        headers=headers_a,
        json={"generation_reason": "manual_regeneration"},
    )
    assert v2_res.status_code == 200
    v2_task_id = v2_res.json()["tasks"][0]["id"]

    # Updating a task on archived v1 roadmap -> 409 Conflict
    archived_patch = client.patch(
        f"/api/v1/roadmaps/tasks/{v1_task_id}/progress",
        headers=headers_a,
        json={"status": "in_progress"},
    )
    assert archived_patch.status_code == 409

    # Invalid allocated_hours <= 0 on weekly plan item -> 422
    bad_hours = client.patch(
        f"/api/v1/planner/weekly/items/{plan_a_item_id}",
        headers=headers_a,
        json={"allocated_hours": 0},
    )
    assert bad_hours.status_code == 422

    # Cross-user isolation: Student B cannot mutate Student A's roadmap task or weekly item -> 404
    headers_b, _ = _register_and_set_career(client, career.id, semester=2, hours=10)
    cross_task = client.patch(
        f"/api/v1/roadmaps/tasks/{v2_task_id}/progress",
        headers=headers_b,
        json={"status": "completed"},
    )
    assert cross_task.status_code == 404

    cross_item = client.patch(
        f"/api/v1/planner/weekly/items/{plan_a_item_id}",
        headers=headers_b,
        json={"is_done": True},
    )
    assert cross_item.status_code == 404
