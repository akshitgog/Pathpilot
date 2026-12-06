"""Adaptive weekly study planner service."""

from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import NotFoundError
from app.engine import WeeklyCandidateTask, generate_weekly_plan
from app.models.planner import WeeklyPlan, WeeklyPlanItem
from app.models.roadmap import RoadmapTask
from app.models.user import StudentProfile, User
from app.schemas.planner import (
    UpdateWeeklyPlanItemRequest,
    WeeklyPlanItemRead,
    WeeklyPlanRead,
)
from app.services import roadmap_service


def _current_week_start() -> date:
    today = datetime.now(timezone.utc).date()
    return today - timedelta(days=today.weekday())


def _serialize_plan_item(item: WeeklyPlanItem) -> WeeklyPlanItemRead:
    task = item.roadmap_task
    return WeeklyPlanItemRead(
        id=item.id,
        weekly_plan_id=item.weekly_plan_id,
        roadmap_task_id=item.roadmap_task_id,
        task_title=task.title if task else "Task",
        task_semester=task.semester if task else 1,
        task_category=task.category if task else "fundamentals",
        task_difficulty=task.difficulty if task else "beginner",
        primary_skill_name=(
            task.primary_skill.name if task and task.primary_skill else None
        ),
        allocated_hours=float(item.allocated_hours),
        day_slot=item.day_slot,  # type: ignore[arg-type]
        is_done=item.is_done,
        order_index=item.order_index,
    )


def _serialize_weekly_plan(
    plan: WeeklyPlan,
    overload_warning: str | None = None,
) -> WeeklyPlanRead:
    warning = overload_warning
    if warning is None and plan.is_overloaded:
        warning = (
            f"Urgent and mandatory tasks exceed your {plan.budget_hours}h weekly study budget. "
            "Focus on the top items first or adjust your available hours in your profile."
        )
    ordered_items = sorted(plan.items, key=lambda i: i.order_index)
    return WeeklyPlanRead(
        id=plan.id,
        user_id=plan.user_id,
        roadmap_id=plan.roadmap_id,
        week_start_date=plan.week_start_date,
        budget_hours=plan.budget_hours,
        planned_hours=float(plan.planned_hours),
        is_overloaded=plan.is_overloaded,
        overload_warning=warning,
        items=[_serialize_plan_item(item) for item in ordered_items],
    )


def _load_weekly_plan_orm(
    db: Session, user_id: UUID, week_start: date
) -> WeeklyPlan | None:
    stmt = (
        select(WeeklyPlan)
        .where(
            WeeklyPlan.user_id == user_id,
            WeeklyPlan.week_start_date == week_start,
        )
        .options(
            selectinload(WeeklyPlan.items)
            .selectinload(WeeklyPlanItem.roadmap_task)
            .selectinload(RoadmapTask.primary_skill)
        )
    )
    return db.scalar(stmt)


def generate_weekly_plan_for_user(db: Session, user: User) -> WeeklyPlanRead:
    """Generate (or refresh) the student's current-week study plan from unlocked tasks."""
    roadmap_orm, roadmap_dto, _, _ = roadmap_service.get_current_roadmap_bundle(db, user)
    profile = db.scalar(select(StudentProfile).where(StudentProfile.user_id == user.id))
    budget_hours = profile.available_hours_per_week if profile is not None else 10
    current_semester = profile.current_semester if profile is not None else 1

    candidates = [
        WeeklyCandidateTask(
            id=t.id,
            title=t.title,
            semester=t.semester,
            estimated_hours=t.estimated_hours,
            logged_hours=t.logged_hours,
            priority_score=t.priority_score,
            is_mandatory=t.is_mandatory,
            is_unlocked=t.is_unlocked,
            status=t.status,
            order_in_semester=t.order_in_semester,
            is_urgent=(t.semester < current_semester and t.status != "completed"),
        )
        for t in roadmap_dto.tasks
    ]

    plan_output = generate_weekly_plan(
        candidates,
        budget_hours=budget_hours,
        current_semester=current_semester,
    )

    week_start = _current_week_start()
    plan = _load_weekly_plan_orm(db, user.id, week_start)
    if plan is None:
        plan = WeeklyPlan(
            user_id=user.id,
            roadmap_id=roadmap_orm.id,
            week_start_date=week_start,
            budget_hours=plan_output.budget_hours,
            planned_hours=Decimal(f"{plan_output.planned_hours:.1f}"),
            is_overloaded=plan_output.is_overloaded,
        )
        db.add(plan)
        db.flush()
    else:
        plan.roadmap_id = roadmap_orm.id
        plan.budget_hours = plan_output.budget_hours
        plan.planned_hours = Decimal(f"{plan_output.planned_hours:.1f}")
        plan.is_overloaded = plan_output.is_overloaded
        plan.items.clear()
        db.flush()

    for item_out in plan_output.items:
        new_item = WeeklyPlanItem(
            weekly_plan_id=plan.id,
            roadmap_task_id=UUID(str(item_out.roadmap_task_id)),
            allocated_hours=Decimal(f"{item_out.allocated_hours:.1f}"),
            day_slot=item_out.day_slot,
            is_done=item_out.is_done,
            order_index=item_out.order_index,
        )
        plan.items.append(new_item)

    db.commit()
    db.expire(plan, ["items"])
    reloaded = _load_weekly_plan_orm(db, user.id, week_start)
    assert reloaded is not None
    return _serialize_weekly_plan(reloaded, overload_warning=plan_output.overload_warning)


def get_weekly_plan(db: Session, user: User) -> WeeklyPlanRead:
    """Fetch the current week's study plan, generating one if missing."""
    week_start = _current_week_start()
    plan = _load_weekly_plan_orm(db, user.id, week_start)
    if plan is None:
        return generate_weekly_plan_for_user(db, user)
    return _serialize_weekly_plan(plan)


def update_weekly_plan_item(
    db: Session,
    user: User,
    item_id: UUID,
    payload: UpdateWeeklyPlanItemRequest,
) -> WeeklyPlanItemRead:
    """Toggle completion, day slot, or allocated hours for a weekly plan item."""
    item = db.scalar(
        select(WeeklyPlanItem)
        .join(WeeklyPlan, WeeklyPlanItem.weekly_plan_id == WeeklyPlan.id)
        .where(WeeklyPlanItem.id == item_id, WeeklyPlan.user_id == user.id)
        .options(
            selectinload(WeeklyPlanItem.roadmap_task).selectinload(RoadmapTask.primary_skill),
            selectinload(WeeklyPlanItem.weekly_plan).selectinload(WeeklyPlan.items),
        )
    )
    if item is None:
        raise NotFoundError("Weekly plan item not found")

    if "is_done" in payload.model_fields_set and payload.is_done is not None:
        item.is_done = payload.is_done
    if "day_slot" in payload.model_fields_set and payload.day_slot is not None:
        item.day_slot = payload.day_slot
    if "allocated_hours" in payload.model_fields_set and payload.allocated_hours is not None:
        item.allocated_hours = Decimal(f"{payload.allocated_hours:.1f}")
        plan = item.weekly_plan
        total_hours = sum(float(sibling.allocated_hours) for sibling in plan.items)
        plan.planned_hours = Decimal(f"{total_hours:.1f}")
        plan.is_overloaded = total_hours > float(plan.budget_hours)

    db.commit()
    db.refresh(item)
    return _serialize_plan_item(item)
