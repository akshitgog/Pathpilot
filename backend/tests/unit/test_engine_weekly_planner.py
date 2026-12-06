"""Unit tests for hour-budgeted weekly planner, day-slot allocation, and overload detection."""

from app.engine.weekly_planner import WeeklyCandidateTask, generate_weekly_plan

VALID_SLOTS = {"mon", "tue", "wed", "thu", "fri", "sat", "sun", "flexible"}


def test_weekly_planner_respects_budget_and_excludes_locked_or_completed() -> None:
    tasks = [
        WeeklyCandidateTask(
            id="done",
            title="Completed Task",
            semester=1,
            estimated_hours=10,
            priority_score=0.99,
            is_unlocked=True,
            status="completed",
        ),
        WeeklyCandidateTask(
            id="locked",
            title="Locked Advanced Task",
            semester=1,
            estimated_hours=6,
            priority_score=0.98,
            is_unlocked=False,
            status="not_started",
        ),
        WeeklyCandidateTask(
            id="t1",
            title="Programming Foundations",
            semester=1,
            estimated_hours=8,
            logged_hours=2.0,
            priority_score=0.90,
            is_mandatory=True,
            is_unlocked=True,
            status="in_progress",
        ),
        WeeklyCandidateTask(
            id="t2",
            title="Git & GitHub",
            semester=1,
            estimated_hours=6,
            priority_score=0.80,
            is_mandatory=True,
            is_unlocked=True,
            status="not_started",
        ),
        WeeklyCandidateTask(
            id="t3",
            title="Linux Basics",
            semester=1,
            estimated_hours=8,
            priority_score=0.70,
            is_mandatory=False,
            is_unlocked=True,
            status="not_started",
        ),
    ]

    plan = generate_weekly_plan(tasks, budget_hours=10, current_semester=1)
    assert plan.budget_hours == 10
    assert plan.planned_hours <= 10.0
    assert plan.planned_hours == 10.0
    assert plan.is_overloaded is False
    assert plan.overload_warning is None

    scheduled_ids = [item.roadmap_task_id for item in plan.items]
    assert "done" not in scheduled_ids
    assert "locked" not in scheduled_ids
    assert scheduled_ids[0] == "t1"
    for item in plan.items:
        assert item.day_slot in VALID_SLOTS
        assert item.allocated_hours >= 0.5


def test_weekly_planner_flags_overload_for_urgent_catchup_tasks() -> None:
    tasks = [
        WeeklyCandidateTask(
            id="catchup-1",
            title="Catch-up Programming Foundations",
            semester=1,
            estimated_hours=14,
            priority_score=0.92,
            is_mandatory=True,
            is_unlocked=True,
            status="not_started",
        ),
        WeeklyCandidateTask(
            id="catchup-2",
            title="Catch-up Arrays & Hashing",
            semester=2,
            estimated_hours=12,
            priority_score=0.88,
            is_mandatory=True,
            is_unlocked=True,
            status="not_started",
        ),
    ]

    plan = generate_weekly_plan(tasks, budget_hours=8, current_semester=5)
    assert plan.is_overloaded is True
    assert plan.urgent_mandatory_hours == 26.0
    assert plan.overload_warning is not None
    assert "26.0" in plan.overload_warning
    assert plan.planned_hours == 8.0


def test_weekly_planner_flags_overload_when_semester_pace_exceeds_budget() -> None:
    tasks = [
        WeeklyCandidateTask(
            id=f"m-{i}",
            title=f"Mandatory Sem 1 Task {i}",
            semester=1,
            estimated_hours=12,
            priority_score=0.85,
            is_mandatory=True,
            is_unlocked=True,
            status="not_started",
        )
        for i in range(6)  # 72 hrs / 12 weeks = 6.0 hrs/week
    ]

    low_budget_plan = generate_weekly_plan(tasks, budget_hours=4, current_semester=1)
    assert low_budget_plan.is_overloaded is True
    assert low_budget_plan.overload_warning is not None
    assert low_budget_plan.planned_hours == 4.0

    healthy_plan = generate_weekly_plan(tasks, budget_hours=10, current_semester=1)
    assert healthy_plan.is_overloaded is False
    assert healthy_plan.overload_warning is None
    assert healthy_plan.planned_hours == 10.0


def test_weekly_planner_falls_back_to_future_semester_when_current_done() -> None:
    tasks = [
        WeeklyCandidateTask(
            id="sem2-task",
            title="OOP & SOLID",
            semester=2,
            estimated_hours=12,
            priority_score=0.85,
            is_mandatory=True,
            is_unlocked=True,
            status="not_started",
        )
    ]

    plan = generate_weekly_plan(tasks, budget_hours=8, current_semester=1)
    assert len(plan.items) == 1
    assert plan.items[0].roadmap_task_id == "sem2-task"
    assert plan.items[0].allocated_hours == 8.0
    assert plan.planned_hours == 8.0


def test_weekly_planner_empty_candidates_returns_empty_plan() -> None:
    plan = generate_weekly_plan([], budget_hours=10, current_semester=1)
    assert plan.items == []
    assert plan.planned_hours == 0.0
    assert plan.is_overloaded is False
