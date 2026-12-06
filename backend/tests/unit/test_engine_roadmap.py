"""Unit tests for 5-factor scoring, 8-semester roadmap builder, and adaptive unlocks."""

import pytest

from app.engine.roadmap_builder import (
    RoadmapTaskStateInput,
    StudentProfileInput,
    TaskTemplateInput,
    build_personalized_roadmap,
    compute_unlocked_and_next_actions,
)
from app.engine.scorer import ScoringWeights, TaskScoringContext, score_task
from app.engine.skill_gap import SkillRequirementInput, StudentSkillInput
from app.seeds.data.careers_and_skills import (
    CAREER_PATHS,
    CAREER_SKILLS,
    SKILL_PREREQUISITES,
    SKILLS,
)
from app.seeds.data.task_templates import TASK_PREREQUISITES, TASK_TEMPLATES


def _build_seed_inputs(career_slug: str = "sde"):
    skill_meta = {s["slug"]: s for s in SKILLS}
    career_meta = next(c for c in CAREER_PATHS if c["slug"] == career_slug)
    career_skills = [
        SkillRequirementInput(
            skill_id=slug,
            skill_slug=slug,
            skill_name=skill_meta[slug]["name"],
            category=skill_meta[slug]["category"],
            required_level=req_level,
            priority_weight=float(weight_str),
            is_mandatory=is_mandatory,
        )
        for slug, req_level, weight_str, is_mandatory in CAREER_SKILLS[career_slug]
    ]
    task_templates = [
        TaskTemplateInput(
            id=t["slug"],
            slug=t["slug"],
            title=t["title"],
            description=t["description"],
            primary_skill_id=t["primary_skill_slug"],
            primary_skill_name=skill_meta[t["primary_skill_slug"]]["name"],
            category=t["category"],
            difficulty=t["difficulty"],
            recommended_semester_min=t["recommended_semester_min"],
            recommended_semester_max=t["recommended_semester_max"],
            estimated_hours=t["estimated_hours"],
            is_active=t["is_active"],
        )
        for t in TASK_TEMPLATES
    ]
    skill_names = {s["slug"]: s["name"] for s in SKILLS}
    return career_meta, career_skills, task_templates, skill_names


def test_scoring_weights_validation_and_structured_explanation() -> None:
    with pytest.raises(ValueError):
        ScoringWeights(w1_career_relevance=0.5, w2_skill_gap=0.5, w3_prerequisite_importance=0.5)

    ctx = TaskScoringContext(
        title="Solve 35 Core Arrays, Strings & HashMap Problems",
        description="Practice sliding window and two-pointer patterns.",
        primary_skill_name="Arrays & Strings",
        recommended_semester_min=2,
        recommended_semester_max=4,
        estimated_hours=16,
        current_semester=2,
        available_hours_per_week=8,
        career_name="Software Development Engineer",
        is_career_skill=True,
        skill_weight=0.95,
        is_mandatory=True,
        required_level=90,
        current_level=None,
        assessment_status="not_assessed",
        direct_dependents_count=3,
        transitive_dependents_count=8,
        prerequisite_titles=["Master Variables, Loops, Functions & Problem Breakdown"],
        downstream_titles=["Master Linked Lists, Stacks, Queues & Monotonic Patterns"],
    )

    score, exp = score_task(ctx)
    assert 0.0 <= score <= 1.0
    assert score > 0.70
    assert "Arrays" in exp.what_to_do
    assert "Software Development Engineer" in exp.why_recommended
    assert "not yet assessed" in exp.why_recommended.lower()
    assert "Not Assessed" in exp.skill_developed
    assert exp.prerequisites_needed == ["Master Variables, Loops, Functions & Problem Breakdown"]
    assert "16 hours" in exp.estimated_effort
    assert "Master Linked Lists" in exp.what_next
    assert set(exp.score_breakdown.keys()) == {
        "career_relevance",
        "skill_gap",
        "prerequisite_importance",
        "academic_relevance",
        "time_feasibility",
        "priority_score",
    }


def test_build_roadmap_year1_vs_year3_catchup_and_prerequisite_ordering() -> None:
    career_meta, career_skills, task_templates, skill_names = _build_seed_inputs("sde")

    # Scenario A: Semester 1 beginner student
    y1_profile = StudentProfileInput(
        current_semester=1,
        academic_year=1,
        available_hours_per_week=12,
        programming_experience="beginner",
        target_career_name=career_meta["name"],
        target_career_slug=career_meta["slug"],
    )
    y1_result = build_personalized_roadmap(
        task_templates,
        TASK_PREREQUISITES,
        career_skills,
        [],
        y1_profile,
        skill_prerequisites=SKILL_PREREQUISITES,
        skill_names=skill_names,
    )

    assert y1_result.cycle_broken is False
    assert len(y1_result.tasks) > 0
    y1_sem_by_id = {t.task_template_id: t.semester for t in y1_result.tasks}
    y1_order_by_id = {
        t.task_template_id: (t.semester, t.order_in_semester) for t in y1_result.tasks
    }
    for task_id, prereq_id in TASK_PREREQUISITES:
        if task_id in y1_sem_by_id and prereq_id in y1_sem_by_id:
            assert y1_sem_by_id[task_id] >= y1_sem_by_id[prereq_id]
            assert y1_order_by_id[prereq_id] < y1_order_by_id[task_id]

    assert min(y1_sem_by_id.values()) == 1

    # Scenario B: Semester 5 student with NO completed tasks yet
    y3_profile = StudentProfileInput(
        current_semester=5,
        academic_year=3,
        available_hours_per_week=12,
        programming_experience="beginner",
        target_career_name=career_meta["name"],
        target_career_slug=career_meta["slug"],
    )
    y3_result = build_personalized_roadmap(
        task_templates,
        TASK_PREREQUISITES,
        career_skills,
        [],
        y3_profile,
        skill_prerequisites=SKILL_PREREQUISITES,
        skill_names=skill_names,
    )

    y3_sem_by_id = {t.task_template_id: t.semester for t in y3_result.tasks}
    # Uncompleted foundational prerequisites must NOT be buried in Semesters 1..4
    assert all(sem >= 5 for sem in y3_sem_by_id.values())
    assert any(sem == 5 for sem in y3_sem_by_id.values())
    assert "sem1-prog-syntax-logic" in y3_sem_by_id
    assert y3_sem_by_id["sem1-prog-syntax-logic"] == 5

    # Prerequisite semester ordering still holds strictly
    for task_id, prereq_id in TASK_PREREQUISITES:
        if task_id in y3_sem_by_id and prereq_id in y3_sem_by_id:
            assert y3_sem_by_id[task_id] >= y3_sem_by_id[prereq_id]


def test_build_roadmap_preserves_completed_tasks_in_earlier_semesters() -> None:
    career_meta, career_skills, task_templates, skill_names = _build_seed_inputs("backend")
    profile = StudentProfileInput(
        current_semester=5,
        academic_year=3,
        available_hours_per_week=12,
        programming_experience="intermediate",
        target_career_name=career_meta["name"],
        target_career_slug=career_meta["slug"],
    )
    completed = {"sem1-prog-syntax-logic", "sem1-git-github-workflow"}

    result = build_personalized_roadmap(
        task_templates,
        TASK_PREREQUISITES,
        career_skills,
        [
            StudentSkillInput(
                skill_id="programming-fundamentals",
                proficiency_level=85,
                assessment_status="verified_quiz",
            )
        ],
        profile,
        skill_prerequisites=SKILL_PREREQUISITES,
        skill_names=skill_names,
        existing_completed_template_ids=completed,
    )
    by_id = {t.task_template_id: t for t in result.tasks}
    assert by_id["sem1-prog-syntax-logic"].semester == 1
    assert by_id["sem1-git-github-workflow"].semester == 1
    # Downstream tasks whose prereqs were completed are unlocked
    assert by_id["sem2-oop-pillars-design"].is_unlocked is True
    assert by_id["sem2-oop-pillars-design"].semester >= 5


def test_distinct_career_goals_produce_distinct_roadmaps() -> None:
    _, sde_skills, templates, names = _build_seed_inputs("sde")
    _, ml_skills, _, _ = _build_seed_inputs("ml-engineer")
    _, fe_skills, _, _ = _build_seed_inputs("frontend")
    profile = StudentProfileInput(current_semester=1, academic_year=1, available_hours_per_week=10)

    sde_roadmap = build_personalized_roadmap(
        templates, TASK_PREREQUISITES, sde_skills, [], profile, skill_names=names
    )
    ml_roadmap = build_personalized_roadmap(
        templates, TASK_PREREQUISITES, ml_skills, [], profile, skill_names=names
    )
    fe_roadmap = build_personalized_roadmap(
        templates, TASK_PREREQUISITES, fe_skills, [], profile, skill_names=names
    )

    sde_ids = {t.task_template_id for t in sde_roadmap.tasks}
    ml_ids = {t.task_template_id for t in ml_roadmap.tasks}
    fe_ids = {t.task_template_id for t in fe_roadmap.tasks}

    assert "sem5-deep-learning-pytorch" in ml_ids
    assert "sem5-deep-learning-pytorch" not in sde_ids
    assert "sem6-ui-architecture-performance" in fe_ids
    assert "sem6-ui-architecture-performance" not in ml_ids
    assert "sem8-lld-machine-coding-drills" in sde_ids
    assert "sem8-lld-machine-coding-drills" not in fe_ids
    assert sde_ids != fe_ids
    assert ml_ids != fe_ids


def test_build_roadmap_handles_cyclic_prerequisites_without_crashing() -> None:
    _, sde_skills, templates, names = _build_seed_inputs("sde")
    profile = StudentProfileInput(current_semester=1, academic_year=1, available_hours_per_week=10)
    cyclic_edges = list(TASK_PREREQUISITES) + [
        ("sem1-prog-syntax-logic", "sem2-arrays-strings-hashing"),
    ]
    result = build_personalized_roadmap(
        templates, cyclic_edges, sde_skills, [], profile, skill_names=names
    )
    assert result.cycle_broken is True
    assert len(result.tasks) > 0


def test_compute_unlocked_and_next_actions_unlocks_on_completion_without_mutating_skills() -> None:
    t1 = RoadmapTaskStateInput(
        id="t1",
        title="Programming Fundamentals",
        semester=1,
        priority_score=0.90,
        status="not_started",
        order_in_semester=0,
    )
    t2 = RoadmapTaskStateInput(
        id="t2",
        title="Arrays & Strings",
        semester=1,
        priority_score=0.95,
        status="not_started",
        order_in_semester=1,
    )
    t3 = RoadmapTaskStateInput(
        id="t3",
        title="Trees & Graphs",
        semester=2,
        priority_score=0.88,
        status="not_started",
        order_in_semester=0,
    )
    deps = [("t2", "t1"), ("t3", "t2")]

    res1 = compute_unlocked_and_next_actions([t1, t2, t3], deps, current_semester=1)
    assert res1.skill_proficiency_mutated is False
    assert res1.unlocked_map == {"t1": True, "t2": False, "t3": False}
    assert [a.task_id for a in res1.next_actions] == ["t1"]

    # Complete t1 -> t2 unlocks, t3 stays locked
    t1.status = "completed"
    res2 = compute_unlocked_and_next_actions([t1, t2, t3], deps, current_semester=1)
    assert res2.skill_proficiency_mutated is False
    assert res2.unlocked_map == {"t1": True, "t2": True, "t3": False}
    assert [a.task_id for a in res2.next_actions] == ["t2"]
    status_t3 = next(s for s in res2.task_statuses if s.task_id == "t3")
    assert status_t3.missing_prerequisite_titles == ["Arrays & Strings"]
