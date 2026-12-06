"""Weekly study planner and allocated task item ORM models."""

from datetime import date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING
import uuid

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Numeric,
    SmallInteger,
    String,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import UUID_PK, utc_now

if TYPE_CHECKING:
    from app.models.roadmap import Roadmap, RoadmapTask
    from app.models.user import User


class WeeklyPlan(Base):
    __tablename__ = "weekly_plans"
    __table_args__ = (
        UniqueConstraint("user_id", "week_start_date", name="uq_weekly_plans_user_week"),
    )

    id: Mapped[UUID_PK]
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    roadmap_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("roadmaps.id", ondelete="CASCADE"), nullable=False
    )
    week_start_date: Mapped[date] = mapped_column(Date, nullable=False)
    budget_hours: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    planned_hours: Mapped[Decimal] = mapped_column(
        Numeric(5, 1), default=Decimal("0.0"), nullable=False
    )
    is_overloaded: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="weekly_plans")
    roadmap: Mapped["Roadmap"] = relationship(back_populates="weekly_plans")
    items: Mapped[list["WeeklyPlanItem"]] = relationship(
        back_populates="weekly_plan",
        order_by="WeeklyPlanItem.order_index",
        cascade="all, delete-orphan",
    )


class WeeklyPlanItem(Base):
    __tablename__ = "weekly_plan_items"
    __table_args__ = (
        CheckConstraint(
            "day_slot IN ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun', 'flexible')",
            name="ck_weekly_plan_items_day_slot",
        ),
    )

    id: Mapped[UUID_PK]
    weekly_plan_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("weekly_plans.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    roadmap_task_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("roadmap_tasks.id", ondelete="CASCADE"),
        nullable=False,
    )
    allocated_hours: Mapped[Decimal] = mapped_column(Numeric(4, 1), nullable=False)
    day_slot: Mapped[str] = mapped_column(String(12), default="flexible", nullable=False)
    is_done: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    order_index: Mapped[int] = mapped_column(SmallInteger, default=0, nullable=False)

    weekly_plan: Mapped["WeeklyPlan"] = relationship(back_populates="items")
    roadmap_task: Mapped["RoadmapTask"] = relationship(back_populates="weekly_plan_items")
