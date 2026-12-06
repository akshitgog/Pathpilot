"""Hour-budgeted adaptive weekly study planner and overload detector."""

from collections.abc import Sequence
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

DaySlot = Literal["mon", "tue", "wed", "thu", "fri", "sat", "sun", "flexible"]
_SLOT_ROTATION: tuple[DaySlot, ...] = (
    "mon",
    "wed",
    "fri",
    "sat",
    "tue",
    "thu",
    "sun",
    "flexible",
)


class WeeklyCandidateTask(BaseModel):
    """Unlocked roadmap task candidate for weekly scheduling."""

    model_config = ConfigDict(from_attributes=True)

    id: str | UUID
    title: str
    semester: int = Field(ge=1, le=8)
    estimated_hours: int = Field(default=6, ge=1)
    logged_hours: float = Field(default=0.0, ge=0.0)
    priority_score: float = 0.0
    is_mandatory: bool = True
    is_unlocked: bool = True
    status: str = "not_started"
    order_in_semester: int = 0
    is_urgent: bool = False


class WeeklyPlanItemOutput(BaseModel):
    """Scheduled task item in a generated weekly study plan."""

    roadmap_task_id: str | UUID
    title: str
    semester: int
    allocated_hours: float
    day_slot: DaySlot
    is_done: bool = False
    order_index: int
    is_mandatory: bool = True
    priority_score: float = 0.0


class WeeklyPlanOutput(BaseModel):
    """Generated weekly plan adhering to weekly hour budget with overload metadata."""

    budget_hours: int
    planned_hours: float
    is_overloaded: bool = False
    overload_warning: str | None = None
    urgent_mandatory_hours: float = 0.0
    deferred_task_ids: list[str | UUID] = Field(default_factory=list)
    items: list[WeeklyPlanItemOutput] = Field(default_factory=list)


def _round_half_hour(value: float) -> float:
    return round(value * 2.0) / 2.0


def generate_weekly_plan(
    tasks: Sequence[WeeklyCandidateTask],
    *,
    budget_hours: int,
    current_semester: int,
    max_items: int = 7,
    semester_weeks: int = 12,
) -> WeeklyPlanOutput:
    """Pack top unlocked tasks for current/catch-up semesters into weekly `budget_hours`.

    - Excludes completed and locked tasks (`is_unlocked=False`).
    - Prioritizes catch-up (`semester < current_semester`), `needs_revision`,
      `in_progress`, mandatory tasks, and higher `priority_score`.
    - Flags `is_overloaded=True` with a helpful warning when urgent mandatory
      tasks (catch-up backlog, `needs_revision`, `is_urgent`, or mandatory
      semester pace) exceed `budget_hours`.
    """
    safe_budget = max(1, int(budget_hours))
    safe_max_items = max(1, int(max_items))

    unlocked_incomplete = [
        t for t in tasks if t.is_unlocked and t.status != "completed"
    ]
    current_and_catchup = [
        t for t in unlocked_incomplete if t.semester <= current_semester
    ]
    candidates = (
        current_and_catchup if current_and_catchup else list(unlocked_incomplete)
    )

    if not candidates:
        return WeeklyPlanOutput(
            budget_hours=safe_budget,
            planned_hours=0.0,
            is_overloaded=False,
            overload_warning=None,
            urgent_mandatory_hours=0.0,
            deferred_task_ids=[],
            items=[],
        )

    def _remaining(task: WeeklyCandidateTask) -> float:
        rem = max(1.0, float(task.estimated_hours) - float(task.logged_hours))
        return _round_half_hour(rem)

    candidates.sort(
        key=lambda t: (
            t.status != "needs_revision",
            not t.is_urgent,
            t.status != "in_progress",
            not t.is_mandatory,
            t.semester > current_semester,
            -float(t.priority_score),
            t.semester,
            t.order_in_semester,
            str(t.id),
        )
    )

    # Compute urgent mandatory workload & semester pace for overload detection.
    urgent_mandatory_hours = sum(
        _remaining(t)
        for t in current_and_catchup
        if t.is_mandatory
        and (t.semester < current_semester or t.is_urgent or t.status == "needs_revision")
    )
    current_sem_mandatory_hours = sum(
        _remaining(t)
        for t in current_and_catchup
        if t.is_mandatory
        and t.semester == current_semester
        and not t.is_urgent
        and t.status != "needs_revision"
    )
    weekly_pace_needed = current_sem_mandatory_hours / max(1, semester_weeks)

    is_overloaded = (
        urgent_mandatory_hours > float(safe_budget)
        or weekly_pace_needed > float(safe_budget)
    )

    overload_warning: str | None = None
    if urgent_mandatory_hours > float(safe_budget):
        overload_warning = (
            f"Mandatory catch-up/urgent tasks require {urgent_mandatory_hours:.1f} hrs, "
            f"exceeding your {safe_budget} hrs/week budget. Focus on the top scheduled "
            "items first or increase your weekly study hours."
        )
    elif weekly_pace_needed > float(safe_budget):
        overload_warning = (
            f"Mandatory Semester {current_semester} workload (~{current_sem_mandatory_hours:.1f} hrs, "
            f"~{weekly_pace_needed:.1f} hrs/week over {semester_weeks} weeks) exceeds your "
            f"{safe_budget} hrs/week budget. Consider raising your weekly hours or pacing across semesters."
        )

    # Two-pass greedy packing within `safe_budget` so multiple concurrent tasks share
    # the week when available, while still filling unused budget up to `safe_budget`.
    remaining_budget = float(safe_budget)
    selected: list[tuple[WeeklyCandidateTask, float]] = []
    per_task_cap = (
        max(3.0, _round_half_hour(safe_budget * 0.5))
        if len(candidates) > 1
        else float(safe_budget)
    )

    for task in candidates:
        if len(selected) >= safe_max_items or remaining_budget < 0.5:
            break
        rem_task = _remaining(task)
        alloc = _round_half_hour(min(rem_task, per_task_cap, remaining_budget))
        if alloc < 0.5:
            continue
        selected.append((task, alloc))
        remaining_budget = round(remaining_budget - alloc, 1)

    # Pass 2: top up selected tasks if budget remains.
    if remaining_budget >= 0.5:
        for idx, (task, alloc) in enumerate(selected):
            if remaining_budget < 0.5:
                break
            rem_task = _remaining(task)
            extra = _round_half_hour(min(rem_task - alloc, remaining_budget))
            if extra >= 0.5:
                selected[idx] = (task, round(alloc + extra, 1))
                remaining_budget = round(remaining_budget - extra, 1)

    selected_keys = {str(t.id) for t, _ in selected}
    deferred_task_ids = [t.id for t in candidates if str(t.id) not in selected_keys]

    items: list[WeeklyPlanItemOutput] = []
    for idx, (task, alloc) in enumerate(selected):
        slot = _SLOT_ROTATION[idx % len(_SLOT_ROTATION)]
        items.append(
            WeeklyPlanItemOutput(
                roadmap_task_id=task.id,
                title=task.title,
                semester=task.semester,
                allocated_hours=round(alloc, 1),
                day_slot=slot,
                is_done=False,
                order_index=idx,
                is_mandatory=task.is_mandatory,
                priority_score=task.priority_score,
            )
        )

    planned_hours = round(sum(item.allocated_hours for item in items), 1)
    return WeeklyPlanOutput(
        budget_hours=safe_budget,
        planned_hours=planned_hours,
        is_overloaded=is_overloaded,
        overload_warning=overload_warning,
        urgent_mandatory_hours=round(urgent_mandatory_hours, 1),
        deferred_task_ids=deferred_task_ids,
        items=items,
    )
