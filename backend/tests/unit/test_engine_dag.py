"""Unit tests for Kahn's BFS topological sorting, tie-breaking, and cycle fallback."""

from app.engine.dag_sorter import (
    SkillNodeInput,
    TaskNodeInput,
    topological_sort_skills,
    topological_sort_tasks,
)
from app.seeds.data.careers_and_skills import SKILL_PREREQUISITES, SKILLS
from app.seeds.data.task_templates import TASK_PREREQUISITES, TASK_TEMPLATES


def test_valid_dag_respects_prerequisites_and_deterministic_tie_breaking() -> None:
    tasks = [
        TaskNodeInput(id="t-b", slug="b-task", recommended_semester_min=1, priority_score=0.50),
        TaskNodeInput(id="t-a", slug="a-task", recommended_semester_min=1, priority_score=0.90),
        TaskNodeInput(id="t-c", slug="c-task", recommended_semester_min=1, priority_score=0.50),
        TaskNodeInput(id="t-d", slug="d-task", recommended_semester_min=2, priority_score=0.99),
        TaskNodeInput(id="t-child", slug="child-task", recommended_semester_min=2, priority_score=0.95),
    ]
    # t-child depends on t-b and t-d
    edges = [
        ("t-child", "t-b"),
        ("t-child", "t-d"),
    ]

    result = topological_sort_tasks(tasks, edges)
    assert result.cycle_broken is False
    assert result.cycle_nodes == []
    assert result.broken_edges == []
    # Sem 1 highest priority first (t-a), then Sem 1 equal priority sorted by slug (t-b, t-c),
    # then Sem 2 t-d, then t-child after both prerequisites.
    assert result.ordered_ids == ["t-a", "t-b", "t-c", "t-d", "t-child"]


def test_topological_sort_handles_cycle_safely_with_fallback() -> None:
    tasks = [
        TaskNodeInput(id="root", slug="0-root", recommended_semester_min=1, priority_score=0.8),
        TaskNodeInput(id="cyc-a", slug="1-cyc-a", recommended_semester_min=2, priority_score=0.9),
        TaskNodeInput(id="cyc-b", slug="2-cyc-b", recommended_semester_min=2, priority_score=0.7),
        TaskNodeInput(id="after", slug="3-after", recommended_semester_min=3, priority_score=0.6),
    ]
    edges = [
        ("cyc-a", "root"),
        ("cyc-a", "cyc-b"),
        ("cyc-b", "cyc-a"),
        ("after", "cyc-b"),
    ]

    result = topological_sort_tasks(tasks, edges)
    assert result.cycle_broken is True
    assert set(result.ordered_ids) == {"root", "cyc-a", "cyc-b", "after"}
    assert result.ordered_ids[0] == "root"
    assert result.ordered_ids[-1] == "after"
    assert set(result.cycle_nodes) == {"cyc-a", "cyc-b"}
    assert len(result.broken_edges) >= 1


def test_topological_sort_handles_self_loop() -> None:
    skills = [
        SkillNodeInput(id="s1", slug="alpha"),
        SkillNodeInput(id="s2", slug="beta"),
    ]
    result = topological_sort_skills(skills, [("s1", "s1"), ("s2", "s1")])
    assert result.cycle_broken is True
    assert result.ordered_ids == ["s1", "s2"]
    assert result.cycle_nodes == ["s1"]


def test_seeded_skills_and_task_templates_dags_are_strictly_acyclic() -> None:
    skill_nodes = [
        SkillNodeInput(id=s["slug"], slug=s["slug"]) for s in SKILLS
    ]
    skill_result = topological_sort_skills(skill_nodes, SKILL_PREREQUISITES)
    assert skill_result.cycle_broken is False
    assert len(skill_result.ordered_ids) == len(SKILLS)

    skill_pos = {sid: idx for idx, sid in enumerate(skill_result.ordered_ids)}
    for skill_slug, prereq_slug in SKILL_PREREQUISITES:
        assert skill_pos[prereq_slug] < skill_pos[skill_slug]

    task_nodes = [
        TaskNodeInput(
            id=t["slug"],
            slug=t["slug"],
            recommended_semester_min=t["recommended_semester_min"],
            priority_score=0.5,
        )
        for t in TASK_TEMPLATES
    ]
    task_result = topological_sort_tasks(task_nodes, TASK_PREREQUISITES)
    assert task_result.cycle_broken is False
    assert len(task_result.ordered_ids) == len(TASK_TEMPLATES)

    task_pos = {tid: idx for idx, tid in enumerate(task_result.ordered_ids)}
    for task_slug, prereq_slug in TASK_PREREQUISITES:
        assert task_pos[prereq_slug] < task_pos[task_slug]
