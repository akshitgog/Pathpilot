"""Task templates, prerequisite DAGs, versioned roadmaps, tasks, and student progress models."""

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING
import uuid

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import UUID_PK, utc_now

if TYPE_CHECKING:
    from app.models.mentor import RecommendationLog
    from app.models.planner import WeeklyPlan, WeeklyPlanItem
    from app.models.taxonomy import CareerPath, Skill
    from app.models.user import User


class TaskTemplate(Base):
    __tablename__ = "task_templates"
    __table_args__ = (
        CheckConstraint(
            "category IN ('fundamentals', 'dsa', 'core_cs', 'development', "
            "'project', 'internship_prep', 'placement_prep')",
            name="ck_task_templates_category",
        ),
        CheckConstraint(
            "difficulty IN ('beginner', 'intermediate', 'advanced')",
            name="ck_task_templates_difficulty",
        ),
        CheckConstraint(
            "recommended_semester_min BETWEEN 1 AND 8",
            name="ck_task_templates_sem_min",
        ),
        CheckConstraint(
            "recommended_semester_max BETWEEN 1 AND 8",
            name="ck_task_templates_sem_max",
        ),
        CheckConstraint(
            "recommended_semester_min <= recommended_semester_max",
            name="ck_task_templates_sem_range",
        ),
    )

    id: Mapped[UUID_PK]
    slug: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    primary_skill_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("skills.id", ondelete="RESTRICT"), index=True, nullable=False
    )
    category: Mapped[str] = mapped_column(String(30), nullable=False)
    difficulty: Mapped[str] = mapped_column(String(20), default="beginner", nullable=False)
    recommended_semester_min: Mapped[int] = mapped_column(SmallInteger, default=1, nullable=False)
    recommended_semester_max: Mapped[int] = mapped_column(SmallInteger, default=8, nullable=False)
    estimated_hours: Mapped[int] = mapped_column(SmallInteger, default=6, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    primary_skill: Mapped["Skill"] = relationship()


class TaskPrerequisite(Base):
    __tablename__ = "task_prerequisites"
    __table_args__ = (
        CheckConstraint(
            "task_template_id <> prerequisite_template_id", name="ck_task_prereq_not_self"
        ),
    )

    task_template_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("task_templates.id", ondelete="CASCADE"), primary_key=True
    )
    prerequisite_template_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("task_templates.id", ondelete="CASCADE"), primary_key=True
    )


class Roadmap(Base):
    __tablename__ = "roadmaps"
    __table_args__ = (
        UniqueConstraint("user_id", "version", name="uq_roadmaps_user_version"),
        CheckConstraint("status IN ('active', 'archived')", name="ck_roadmaps_status"),
    )

    id: Mapped[UUID_PK]
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    career_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("career_paths.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="active", nullable=False)
    generation_reason: Mapped[str] = mapped_column(
        String(120), default="initial_generation", nullable=False
    )
    generated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="roadmaps")
    career: Mapped["CareerPath"] = relationship()
    tasks: Mapped[list["RoadmapTask"]] = relationship(
        back_populates="roadmap",
        order_by="(RoadmapTask.semester, RoadmapTask.order_in_semester)",
        cascade="all, delete-orphan",
    )
    weekly_plans: Mapped[list["WeeklyPlan"]] = relationship(
        back_populates="roadmap", cascade="all, delete-orphan"
    )
    recommendation_logs: Mapped[list["RecommendationLog"]] = relationship(
        back_populates="roadmap", cascade="all, delete-orphan"
    )


class RoadmapTask(Base):
    __tablename__ = "roadmap_tasks"
    __table_args__ = (
        CheckConstraint("semester BETWEEN 1 AND 8", name="ck_roadmap_tasks_semester"),
        Index("ix_roadmap_tasks_roadmap_semester", "roadmap_id", "semester"),
    )

    id: Mapped[UUID_PK]
    roadmap_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("roadmaps.id", ondelete="CASCADE"), index=True, nullable=False
    )
    task_template_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("task_templates.id", ondelete="SET NULL"),
        nullable=True,
    )
    primary_skill_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("skills.id", ondelete="SET NULL"), nullable=True
    )
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    semester: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    category: Mapped[str] = mapped_column(String(40), nullable=False)
    difficulty: Mapped[str] = mapped_column(String(20), nullable=False)
    estimated_hours: Mapped[int] = mapped_column(SmallInteger, default=4, nullable=False)
    priority_score: Mapped[Decimal] = mapped_column(
        Numeric(5, 3), default=Decimal("0.000"), nullable=False
    )
    is_mandatory: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    explanation_text: Mapped[str] = mapped_column(Text, default="", nullable=False)
    next_step_text: Mapped[str] = mapped_column(Text, default="", nullable=False)
    order_in_semester: Mapped[int] = mapped_column(SmallInteger, default=0, nullable=False)

    roadmap: Mapped["Roadmap"] = relationship(back_populates="tasks")
    task_template: Mapped["TaskTemplate | None"] = relationship()
    primary_skill: Mapped["Skill | None"] = relationship()
    progress_entries: Mapped[list["StudentProgress"]] = relationship(
        back_populates="roadmap_task", cascade="all, delete-orphan"
    )
    weekly_plan_items: Mapped[list["WeeklyPlanItem"]] = relationship(
        back_populates="roadmap_task", cascade="all, delete-orphan"
    )


class RoadmapTaskDependency(Base):
    __tablename__ = "roadmap_task_dependencies"
    __table_args__ = (
        CheckConstraint("task_id <> prerequisite_task_id", name="ck_roadmap_task_dep_not_self"),
    )

    task_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("roadmap_tasks.id", ondelete="CASCADE"), primary_key=True
    )
    prerequisite_task_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("roadmap_tasks.id", ondelete="CASCADE"), primary_key=True
    )


class StudentProgress(Base):
    __tablename__ = "student_progress"
    __table_args__ = (
        UniqueConstraint("user_id", "roadmap_task_id", name="uq_student_progress_user_task"),
        CheckConstraint(
            "status IN ('not_started', 'in_progress', 'completed', 'needs_revision')",
            name="ck_student_progress_status",
        ),
        Index("ix_student_progress_user_status", "user_id", "status"),
    )

    id: Mapped[UUID_PK]
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    roadmap_task_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("roadmap_tasks.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    status: Mapped[str] = mapped_column(String(20), default="not_started", nullable=False)
    logged_hours: Mapped[Decimal] = mapped_column(
        Numeric(5, 1), default=Decimal("0.0"), nullable=False
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    completion_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="student_progress")
    roadmap_task: Mapped["RoadmapTask"] = relationship(back_populates="progress_entries")
