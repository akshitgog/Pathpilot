"""Idempotent database seed runner for PathPilot.

Usage:
    python -m app.seeds.seed_runner
    # or from Python:
    from app.seeds import run_seeds
    run_seeds(db)
"""

from collections import defaultdict, deque
from datetime import datetime, timezone
import os

from sqlalchemy import select
from sqlalchemy.orm import Session

import app.models  # noqa: F401 — ensure all ORM mappers are registered
from app.core.config import get_settings
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.assessment import (
    Assessment,
    AssessmentQuestion,
    StudentSkill,
)
from app.models.career_prep import (
    CompanyProfile,
    DsaProblem,
    DsaTopic,
    Opportunity,
)
from app.models.mentor import AiProviderConfig
from app.models.resources import LearningResource, Project, ProjectSkill
from app.models.roadmap import TaskPrerequisite, TaskTemplate
from app.models.taxonomy import (
    CareerPath,
    CareerSkill,
    Skill,
    SkillAlias,
    SkillPrerequisite,
)
from app.models.user import StudentProfile, User
from app.seeds.data.assessments import ONBOARDING_ASSESSMENT, ONBOARDING_QUESTIONS
from app.seeds.data.career_prep import (
    COMPANY_PROFILES,
    DSA_PROBLEMS,
    DSA_TOPICS,
    OPPORTUNITIES,
)
from app.seeds.data.careers_and_skills import (
    CAREER_PATHS,
    CAREER_SKILLS,
    SKILL_ALIASES,
    SKILL_PREREQUISITES,
    SKILLS,
    validate_career_skill_weights,
)
from app.seeds.data.resources_and_projects import LEARNING_RESOURCES, PROJECTS
from app.seeds.data.task_templates import TASK_PREREQUISITES, TASK_TEMPLATES


def assert_acyclic_dag(nodes: set[str], edges: list[tuple[str, str]], label: str) -> None:
    """Validate via Kahn's algorithm that `(node, prerequisite)` edges form a strict DAG."""
    in_degree: dict[str, int] = {node: 0 for node in nodes}
    dependents: dict[str, list[str]] = defaultdict(list)

    for node, prereq in edges:
        if node not in nodes:
            raise ValueError(f"{label}: unknown node '{node}'")
        if prereq not in nodes:
            raise ValueError(f"{label}: unknown prerequisite '{prereq}'")
        if node == prereq:
            raise ValueError(f"{label}: self-loop detected on '{node}'")
        dependents[prereq].append(node)
        in_degree[node] += 1

    queue: deque[str] = deque(n for n, deg in in_degree.items() if deg == 0)
    visited = 0
    while queue:
        current = queue.popleft()
        visited += 1
        for nxt in dependents[current]:
            in_degree[nxt] -= 1
            if in_degree[nxt] == 0:
                queue.append(nxt)

    if visited != len(nodes):
        cyclic = sorted(n for n, deg in in_degree.items() if deg > 0)
        raise ValueError(f"{label}: cycle detected involving nodes: {cyclic}")


def _should_seed_demo_users() -> bool:
    settings = get_settings()
    default_flag = "true" if settings.is_development else "false"
    raw = os.getenv("SEED_DEMO_USERS", default_flag).strip().lower()
    return raw in {"1", "true", "yes", "on"}


def _seed_career_paths(db: Session) -> dict[str, CareerPath]:
    existing = {c.slug: c for c in db.scalars(select(CareerPath)).all()}
    result: dict[str, CareerPath] = {}
    for item in CAREER_PATHS:
        slug = item["slug"]
        career = existing.get(slug)
        if career is None:
            career = CareerPath(**item)
            db.add(career)
        else:
            career.name = item["name"]
            career.description = item["description"]
            career.typical_roles = item["typical_roles"]
            career.is_active = item["is_active"]
        result[slug] = career
    db.flush()
    return result


def _seed_skills(db: Session) -> dict[str, Skill]:
    existing = {s.slug: s for s in db.scalars(select(Skill)).all()}
    result: dict[str, Skill] = {}
    for item in SKILLS:
        slug = item["slug"]
        skill = existing.get(slug)
        if skill is None:
            skill = Skill(**item)
            db.add(skill)
        else:
            skill.name = item["name"]
            skill.category = item["category"]
            skill.description = item["description"]
        result[slug] = skill
    db.flush()
    return result


def _seed_skill_aliases(db: Session, skill_map: dict[str, Skill]) -> int:
    existing = {a.alias: a for a in db.scalars(select(SkillAlias)).all()}
    count = 0
    for skill_slug, alias_text in SKILL_ALIASES:
        skill = skill_map[skill_slug]
        record = existing.get(alias_text)
        if record is None:
            record = SkillAlias(skill_id=skill.id, alias=alias_text)
            db.add(record)
            existing[alias_text] = record
        else:
            record.skill_id = skill.id
        count += 1
    db.flush()
    return count


def _seed_skill_prerequisites(db: Session, skill_map: dict[str, Skill]) -> int:
    existing_pairs = {
        (row.skill_id, row.prerequisite_skill_id)
        for row in db.scalars(select(SkillPrerequisite)).all()
    }
    count = 0
    for skill_slug, prereq_slug in SKILL_PREREQUISITES:
        pair = (skill_map[skill_slug].id, skill_map[prereq_slug].id)
        if pair not in existing_pairs:
            db.add(SkillPrerequisite(skill_id=pair[0], prerequisite_skill_id=pair[1]))
            existing_pairs.add(pair)
        count += 1
    db.flush()
    return count


def _seed_career_skills(
    db: Session, career_map: dict[str, CareerPath], skill_map: dict[str, Skill]
) -> int:
    from decimal import Decimal

    existing = {
        (cs.career_id, cs.skill_id): cs
        for cs in db.scalars(select(CareerSkill)).all()
    }
    count = 0
    for career_slug, entries in CAREER_SKILLS.items():
        career = career_map[career_slug]
        for skill_slug, req_level, weight_str, is_mandatory in entries:
            skill = skill_map[skill_slug]
            key = (career.id, skill.id)
            record = existing.get(key)
            weight = Decimal(weight_str)
            if record is None:
                record = CareerSkill(
                    career_id=career.id,
                    skill_id=skill.id,
                    required_level=req_level,
                    priority_weight=weight,
                    is_mandatory=is_mandatory,
                )
                db.add(record)
                existing[key] = record
            else:
                record.required_level = req_level
                record.priority_weight = weight
                record.is_mandatory = is_mandatory
            count += 1
    db.flush()
    return count


def _seed_task_templates(
    db: Session, skill_map: dict[str, Skill]
) -> dict[str, TaskTemplate]:
    existing = {t.slug: t for t in db.scalars(select(TaskTemplate)).all()}
    result: dict[str, TaskTemplate] = {}
    for item in TASK_TEMPLATES:
        slug = item["slug"]
        skill = skill_map[item["primary_skill_slug"]]
        tpl = existing.get(slug)
        if tpl is None:
            tpl = TaskTemplate(
                slug=slug,
                title=item["title"],
                description=item["description"],
                primary_skill_id=skill.id,
                category=item["category"],
                difficulty=item["difficulty"],
                recommended_semester_min=item["recommended_semester_min"],
                recommended_semester_max=item["recommended_semester_max"],
                estimated_hours=item["estimated_hours"],
                is_active=item["is_active"],
            )
            db.add(tpl)
        else:
            tpl.title = item["title"]
            tpl.description = item["description"]
            tpl.primary_skill_id = skill.id
            tpl.category = item["category"]
            tpl.difficulty = item["difficulty"]
            tpl.recommended_semester_min = item["recommended_semester_min"]
            tpl.recommended_semester_max = item["recommended_semester_max"]
            tpl.estimated_hours = item["estimated_hours"]
            tpl.is_active = item["is_active"]
        result[slug] = tpl
    db.flush()
    return result


def _seed_task_prerequisites(
    db: Session, task_map: dict[str, TaskTemplate]
) -> int:
    existing_pairs = {
        (row.task_template_id, row.prerequisite_template_id)
        for row in db.scalars(select(TaskPrerequisite)).all()
    }
    count = 0
    for task_slug, prereq_slug in TASK_PREREQUISITES:
        task = task_map[task_slug]
        prereq = task_map[prereq_slug]
        if prereq.recommended_semester_min > task.recommended_semester_min:
            raise ValueError(
                f"Semester ordering mismatch: {prereq_slug} (sem {prereq.recommended_semester_min}) "
                f"cannot be prerequisite of {task_slug} (sem {task.recommended_semester_min})"
            )
        pair = (task.id, prereq.id)
        if pair not in existing_pairs:
            db.add(
                TaskPrerequisite(
                    task_template_id=pair[0],
                    prerequisite_template_id=pair[1],
                )
            )
            existing_pairs.add(pair)
        count += 1
    db.flush()
    return count


def _seed_assessments(db: Session, skill_map: dict[str, Skill]) -> int:
    assessment = db.scalar(
        select(Assessment).where(Assessment.slug == ONBOARDING_ASSESSMENT["slug"])
    )
    if assessment is None:
        assessment = Assessment(**ONBOARDING_ASSESSMENT)
        db.add(assessment)
        db.flush()
    else:
        assessment.title = ONBOARDING_ASSESSMENT["title"]
        assessment.description = ONBOARDING_ASSESSMENT["description"]
        assessment.assessment_type = ONBOARDING_ASSESSMENT["assessment_type"]
        assessment.is_active = ONBOARDING_ASSESSMENT["is_active"]
        db.flush()

    existing_qs = {
        q.order_index: q
        for q in db.scalars(
            select(AssessmentQuestion).where(AssessmentQuestion.assessment_id == assessment.id)
        ).all()
    }
    for item in ONBOARDING_QUESTIONS:
        order_idx = item["order_index"]
        skill = skill_map[item["skill_slug"]]
        q = existing_qs.get(order_idx)
        if q is None:
            q = AssessmentQuestion(
                assessment_id=assessment.id,
                skill_id=skill.id,
                question_type=item["question_type"],
                prompt=item["prompt"],
                options_json=item["options_json"],
                correct_answer_json=item["correct_answer_json"],
                difficulty=item["difficulty"],
                weight=item["weight"],
                order_index=order_idx,
            )
            db.add(q)
        else:
            q.skill_id = skill.id
            q.question_type = item["question_type"]
            q.prompt = item["prompt"]
            q.options_json = item["options_json"]
            q.correct_answer_json = item["correct_answer_json"]
            q.difficulty = item["difficulty"]
            q.weight = item["weight"]
    db.flush()
    return len(ONBOARDING_QUESTIONS)


def _seed_learning_resources(
    db: Session, skill_map: dict[str, Skill], now: datetime
) -> int:
    existing = {
        (r.skill_id, r.url): r
        for r in db.scalars(select(LearningResource)).all()
    }
    count = 0
    for item in LEARNING_RESOURCES:
        skill = skill_map[item["skill_slug"]]
        key = (skill.id, item["url"])
        res = existing.get(key)
        if res is None:
            res = LearningResource(
                skill_id=skill.id,
                title=item["title"],
                resource_type=item["resource_type"],
                url=item["url"],
                provider_name=item["provider_name"],
                difficulty_level=item["difficulty_level"],
                is_free=item["is_free"],
                last_checked_at=now,
                is_active=True,
            )
            db.add(res)
            existing[key] = res
        else:
            res.title = item["title"]
            res.resource_type = item["resource_type"]
            res.provider_name = item["provider_name"]
            res.difficulty_level = item["difficulty_level"]
            res.is_free = item["is_free"]
            res.is_active = True
        count += 1
    db.flush()
    return count


def _seed_projects(
    db: Session, career_map: dict[str, CareerPath], skill_map: dict[str, Skill]
) -> int:
    existing_projects = {p.title: p for p in db.scalars(select(Project)).all()}
    existing_links = {
        (ps.project_id, ps.skill_id)
        for ps in db.scalars(select(ProjectSkill)).all()
    }

    for item in PROJECTS:
        career = career_map.get(item["career_slug"]) if item.get("career_slug") else None
        project = existing_projects.get(item["title"])
        if project is None:
            project = Project(
                title=item["title"],
                description=item["description"],
                difficulty=item["difficulty"],
                category=item["category"],
                technology_stack=item["technology_stack"],
                expected_outcome=item["expected_outcome"],
                learning_objectives=item["learning_objectives"],
                career_id=career.id if career else None,
            )
            db.add(project)
            db.flush()
            existing_projects[item["title"]] = project
        else:
            project.description = item["description"]
            project.difficulty = item["difficulty"]
            project.category = item["category"]
            project.technology_stack = item["technology_stack"]
            project.expected_outcome = item["expected_outcome"]
            project.learning_objectives = item["learning_objectives"]
            project.career_id = career.id if career else None

        for skill_slug in item["skill_slugs"]:
            skill = skill_map[skill_slug]
            link_key = (project.id, skill.id)
            if link_key not in existing_links:
                db.add(ProjectSkill(project_id=project.id, skill_id=skill.id))
                existing_links.add(link_key)
    db.flush()
    return len(PROJECTS)


def _seed_dsa(db: Session) -> tuple[int, int]:
    existing_topics = {t.slug: t for t in db.scalars(select(DsaTopic)).all()}
    topic_map: dict[str, DsaTopic] = {}

    for item in DSA_TOPICS:
        slug = item["slug"]
        topic = existing_topics.get(slug)
        if topic is None:
            topic = DsaTopic(
                slug=slug,
                name=item["name"],
                order_index=item["order_index"],
                practice_guide_url=item["practice_guide_url"],
            )
            db.add(topic)
        else:
            topic.name = item["name"]
            topic.order_index = item["order_index"]
            topic.practice_guide_url = item["practice_guide_url"]
        topic_map[slug] = topic
    db.flush()

    for item in DSA_TOPICS:
        topic = topic_map[item["slug"]]
        prereq_slug = item["prerequisite_slug"]
        topic.prerequisite_topic_id = topic_map[prereq_slug].id if prereq_slug else None
    db.flush()

    existing_problems = {
        (p.topic_id, p.title): p for p in db.scalars(select(DsaProblem)).all()
    }
    for item in DSA_PROBLEMS:
        topic = topic_map[item["topic_slug"]]
        key = (topic.id, item["title"])
        prob = existing_problems.get(key)
        if prob is None:
            prob = DsaProblem(
                topic_id=topic.id,
                title=item["title"],
                difficulty=item["difficulty"],
                platform_name=item["platform_name"],
                external_url=item["external_url"],
                is_core_sheet=item["is_core_sheet"],
            )
            db.add(prob)
            existing_problems[key] = prob
        else:
            prob.difficulty = item["difficulty"]
            prob.platform_name = item["platform_name"]
            prob.external_url = item["external_url"]
            prob.is_core_sheet = item["is_core_sheet"]
    db.flush()
    return len(DSA_TOPICS), len(DSA_PROBLEMS)


def _seed_opportunities(
    db: Session, skill_map: dict[str, Skill], now: datetime
) -> int:
    existing = {o.title: o for o in db.scalars(select(Opportunity)).all()}
    for item in OPPORTUNITIES:
        skill_ids = [str(skill_map[slug].id) for slug in item["required_skill_slugs"]]
        opp = existing.get(item["title"])
        if opp is None:
            opp = Opportunity(
                opportunity_type=item["opportunity_type"],
                title=item["title"],
                description=item["description"],
                target_semester_min=item["target_semester_min"],
                required_skill_ids=skill_ids,
                checklist_json=item["checklist_json"],
                external_url=item["external_url"],
                is_external=item["is_external"],
                last_verified_at=now,
            )
            db.add(opp)
            existing[item["title"]] = opp
        else:
            opp.opportunity_type = item["opportunity_type"]
            opp.description = item["description"]
            opp.target_semester_min = item["target_semester_min"]
            opp.required_skill_ids = skill_ids
            opp.checklist_json = item["checklist_json"]
            opp.external_url = item["external_url"]
            opp.is_external = item["is_external"]
    db.flush()
    return len(OPPORTUNITIES)


def _seed_company_profiles(db: Session, now: datetime) -> int:
    existing = {c.slug: c for c in db.scalars(select(CompanyProfile)).all()}
    for item in COMPANY_PROFILES:
        company = existing.get(item["slug"])
        if company is None:
            company = CompanyProfile(
                slug=item["slug"],
                name=item["name"],
                role_focus=item["role_focus"],
                eligibility_summary=item["eligibility_summary"],
                hiring_stages_json=item["hiring_stages_json"],
                frequent_topics=item["frequent_topics"],
                source_attribution=item["source_attribution"],
                data_confidence=item["data_confidence"],
                last_verified_at=now,
            )
            db.add(company)
            existing[item["slug"]] = company
        else:
            company.name = item["name"]
            company.role_focus = item["role_focus"]
            company.eligibility_summary = item["eligibility_summary"]
            company.hiring_stages_json = item["hiring_stages_json"]
            company.frequent_topics = item["frequent_topics"]
            company.source_attribution = item["source_attribution"]
            company.data_confidence = item["data_confidence"]
    db.flush()
    return len(COMPANY_PROFILES)


def _seed_ai_provider_config(db: Session) -> int:
    config = db.get(AiProviderConfig, 1)
    if config is None:
        config = AiProviderConfig(
            id=1,
            ai_enabled=True,
            routing_mode="cloud_auto",
            primary_model="gemini/gemini-3.5-flash-lite",
            fallback_models=[
                "groq/openai/gpt-oss-20b",
                "groq/qwen/qwen3.8-27b",
                "openrouter/free",
            ],
            max_context_turns=6,
        )
        db.add(config)
        db.flush()
    return 1


def _seed_demo_users(
    db: Session,
    career_map: dict[str, CareerPath],
    skill_map: dict[str, Skill],
    now: datetime,
) -> int:
    if not _should_seed_demo_users():
        return 0

    created_or_verified = 0

    # 1. Demo Student (Semester 3 SDE with completed profile)
    student_email = "student.demo@pathpilot.dev"
    student = db.scalar(select(User).where(User.email == student_email))
    if student is None:
        student = User(
            name="Aarav Sharma (Demo Student)",
            email=student_email,
            password_hash=hash_password("DemoStudent@2026"),
            role="student",
            is_active=True,
        )
        db.add(student)
        db.flush()
    created_or_verified += 1

    sde_career = career_map["sde"]
    profile = db.scalar(select(StudentProfile).where(StudentProfile.user_id == student.id))
    if profile is None:
        profile = StudentProfile(
            user_id=student.id,
            college="National Institute of Technology (Demo)",
            degree="B.Tech",
            branch="Computer Science & Engineering (CSE)",
            academic_year=2,
            current_semester=3,
            target_career_id=sde_career.id,
            programming_experience="intermediate",
            available_hours_per_week=14,
            preferred_learning_style="hands_on",
            career_objectives=(
                "Build strong DSA, core CS, and backend engineering skills for "
                "Year 3 SDE summer internships."
            ),
            onboarding_completed=True,
        )
        db.add(profile)
        db.flush()

    existing_skills = db.scalars(
        select(StudentSkill).where(StudentSkill.user_id == student.id)
    ).all()
    if not existing_skills:
        baseline_skills = [
            ("programming-fundamentals", 78, "verified_quiz"),
            ("python", 72, "verified_quiz"),
            ("cpp-java", 65, "self_reported"),
            ("git-github", 70, "verified_quiz"),
            ("arrays-strings", 60, "verified_quiz"),
            ("oop", 55, "verified_quiz"),
            ("sql-dbms", 45, "self_reported"),
            ("html-css-js", 50, "verified_quiz"),
        ]
        for skill_slug, level, status in baseline_skills:
            skill = skill_map[skill_slug]
            db.add(
                StudentSkill(
                    user_id=student.id,
                    skill_id=skill.id,
                    proficiency_level=level,
                    assessment_status=status,
                    last_verified_at=now if status == "verified_quiz" else None,
                )
            )
        db.flush()

    # 2. Demo Admin
    admin_email = "admin.demo@pathpilot.dev"
    admin = db.scalar(select(User).where(User.email == admin_email))
    if admin is None:
        admin = User(
            name="PathPilot Admin (Demo)",
            email=admin_email,
            password_hash=hash_password("DemoAdmin@2026"),
            role="admin",
            is_active=True,
        )
        db.add(admin)
        db.flush()
    created_or_verified += 1

    return created_or_verified


def run_seeds(db: Session, *, commit: bool = True) -> dict[str, int]:
    """Run all PathPilot seeders idempotently and verify DAG acyclicity."""
    validate_career_skill_weights()
    skill_slugs = {item["slug"] for item in SKILLS}
    task_slugs = {item["slug"] for item in TASK_TEMPLATES}
    assert_acyclic_dag(skill_slugs, SKILL_PREREQUISITES, "skill_prerequisites")
    assert_acyclic_dag(task_slugs, TASK_PREREQUISITES, "task_prerequisites")

    now = datetime.now(timezone.utc)

    career_map = _seed_career_paths(db)
    skill_map = _seed_skills(db)
    alias_count = _seed_skill_aliases(db, skill_map)
    skill_prereq_count = _seed_skill_prerequisites(db, skill_map)
    career_skill_count = _seed_career_skills(db, career_map, skill_map)
    task_map = _seed_task_templates(db, skill_map)
    task_prereq_count = _seed_task_prerequisites(db, task_map)
    question_count = _seed_assessments(db, skill_map)
    resource_count = _seed_learning_resources(db, skill_map, now)
    project_count = _seed_projects(db, career_map, skill_map)
    dsa_topic_count, dsa_problem_count = _seed_dsa(db)
    opportunity_count = _seed_opportunities(db, skill_map, now)
    company_count = _seed_company_profiles(db, now)
    ai_config_count = _seed_ai_provider_config(db)
    demo_user_count = _seed_demo_users(db, career_map, skill_map, now)

    if commit:
        db.commit()

    return {
        "career_paths": len(career_map),
        "skills": len(skill_map),
        "skill_aliases": alias_count,
        "skill_prerequisites": skill_prereq_count,
        "career_skills": career_skill_count,
        "task_templates": len(task_map),
        "task_prerequisites": task_prereq_count,
        "assessment_questions": question_count,
        "learning_resources": resource_count,
        "projects": project_count,
        "dsa_topics": dsa_topic_count,
        "dsa_problems": dsa_problem_count,
        "opportunities": opportunity_count,
        "company_profiles": company_count,
        "ai_provider_configs": ai_config_count,
        "demo_users": demo_user_count,
    }


def main() -> None:
    """CLI entrypoint for `python -m app.seeds.seed_runner`."""
    db = SessionLocal()
    try:
        counts = run_seeds(db)
        print("PathPilot database seeded successfully:")
        for key, value in counts.items():
            print(f"  - {key}: {value}")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
