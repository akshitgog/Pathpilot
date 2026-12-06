"""Learning resources, portfolio projects, project skills, and student project tracker models."""

from datetime import datetime
from typing import TYPE_CHECKING
import uuid

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import UUID_PK, TextArrayType, utc_now

if TYPE_CHECKING:
    from app.models.taxonomy import CareerPath, Skill
    from app.models.user import User


class LearningResource(Base):
    __tablename__ = "learning_resources"
    __table_args__ = (
        CheckConstraint(
            "resource_type IN ('documentation', 'course', 'video', 'article', 'practice', 'book')",
            name="ck_learning_resources_type",
        ),
        CheckConstraint(
            "difficulty_level IN ('beginner', 'intermediate', 'advanced')",
            name="ck_learning_resources_diff",
        ),
    )

    id: Mapped[UUID_PK]
    skill_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("skills.id", ondelete="CASCADE"), index=True, nullable=False
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(20), nullable=False)
    url: Mapped[str] = mapped_column(Text, nullable=False)
    provider_name: Mapped[str] = mapped_column(String(80), default="", nullable=False)
    difficulty_level: Mapped[str] = mapped_column(String(20), default="beginner", nullable=False)
    is_free: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    last_checked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    skill: Mapped["Skill"] = relationship(back_populates="learning_resources")


class Project(Base):
    __tablename__ = "projects"
    __table_args__ = (
        CheckConstraint(
            "difficulty IN ('beginner', 'intermediate', 'advanced')",
            name="ck_projects_difficulty",
        ),
    )

    id: Mapped[UUID_PK]
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    difficulty: Mapped[str] = mapped_column(String(20), default="beginner", nullable=False)
    category: Mapped[str] = mapped_column(String(60), default="", nullable=False)
    technology_stack: Mapped[list[str]] = mapped_column(
        TextArrayType, default=list, nullable=False
    )
    expected_outcome: Mapped[str] = mapped_column(Text, default="", nullable=False)
    learning_objectives: Mapped[list[str]] = mapped_column(
        TextArrayType, default=list, nullable=False
    )
    career_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("career_paths.id", ondelete="SET NULL"), nullable=True
    )

    career: Mapped["CareerPath | None"] = relationship(back_populates="projects")
    project_skills: Mapped[list["ProjectSkill"]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )
    student_projects: Mapped[list["StudentProject"]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )


class ProjectSkill(Base):
    __tablename__ = "project_skills"

    project_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), primary_key=True
    )
    skill_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True
    )

    project: Mapped["Project"] = relationship(back_populates="project_skills")
    skill: Mapped["Skill"] = relationship()


class StudentProject(Base):
    __tablename__ = "student_projects"
    __table_args__ = (
        UniqueConstraint("user_id", "project_id", name="uq_student_projects_user_project"),
        CheckConstraint(
            "status IN ('planned', 'in_progress', 'completed')",
            name="ck_student_projects_status",
        ),
    )

    id: Mapped[UUID_PK]
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(20), default="planned", nullable=False)
    repo_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="student_projects")
    project: Mapped["Project"] = relationship(back_populates="student_projects")
