"""User, password reset token, and student profile ORM models."""

from datetime import datetime
from typing import TYPE_CHECKING
import uuid

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, SmallInteger, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import UUID_PK, utc_now

if TYPE_CHECKING:
    from app.models.assessment import AssessmentAttempt, StudentSkill
    from app.models.career_prep import (
        StudentCompanyPrep,
        StudentDsaProgress,
        StudentOpportunityProgress,
    )
    from app.models.mentor import AiChatSession, RecommendationLog
    from app.models.planner import WeeklyPlan
    from app.models.resources import StudentProject
    from app.models.roadmap import Roadmap, StudentProgress
    from app.models.taxonomy import CareerPath


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("role IN ('student', 'admin')", name="ck_users_role"),
    )

    id: Mapped[UUID_PK]
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    role: Mapped[str] = mapped_column(String(20), default="student", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )

    profile: Mapped["StudentProfile | None"] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    password_reset_tokens: Mapped[list["PasswordResetToken"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    student_skills: Mapped[list["StudentSkill"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    assessment_attempts: Mapped[list["AssessmentAttempt"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    roadmaps: Mapped[list["Roadmap"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    student_progress: Mapped[list["StudentProgress"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    weekly_plans: Mapped[list["WeeklyPlan"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    student_projects: Mapped[list["StudentProject"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    student_dsa_progress: Mapped[list["StudentDsaProgress"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    student_opportunity_progress: Mapped[list["StudentOpportunityProgress"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    student_company_prep: Mapped[list["StudentCompanyPrep"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    ai_chat_sessions: Mapped[list["AiChatSession"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    recommendation_logs: Mapped[list["RecommendationLog"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )


class PasswordResetToken(Base):
    __tablename__ = "password_reset_tokens"

    id: Mapped[UUID_PK]
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    token_hash: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="password_reset_tokens")


class StudentProfile(Base):
    __tablename__ = "student_profiles"
    __table_args__ = (
        CheckConstraint("academic_year BETWEEN 1 AND 4", name="ck_student_profiles_year"),
        CheckConstraint("current_semester BETWEEN 1 AND 8", name="ck_student_profiles_sem"),
        CheckConstraint(
            "programming_experience IN ('none', 'beginner', 'intermediate', 'advanced')",
            name="ck_student_profiles_exp",
        ),
        CheckConstraint("available_hours_per_week BETWEEN 1 AND 80", name="ck_student_profiles_hrs"),
        CheckConstraint(
            "preferred_learning_style IN ('visual', 'reading', 'hands_on', 'mixed')",
            name="ck_student_profiles_style",
        ),
    )

    id: Mapped[UUID_PK]
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    college: Mapped[str] = mapped_column(String(200), default="", nullable=False)
    degree: Mapped[str] = mapped_column(String(80), default="B.Tech", nullable=False)
    branch: Mapped[str] = mapped_column(String(100), default="", nullable=False)
    academic_year: Mapped[int] = mapped_column(SmallInteger, default=1, nullable=False)
    current_semester: Mapped[int] = mapped_column(SmallInteger, default=1, nullable=False)
    target_career_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("career_paths.id", ondelete="SET NULL"), nullable=True
    )
    programming_experience: Mapped[str] = mapped_column(
        String(20), default="beginner", nullable=False
    )
    available_hours_per_week: Mapped[int] = mapped_column(SmallInteger, default=10, nullable=False)
    preferred_learning_style: Mapped[str] = mapped_column(
        String(20), default="mixed", nullable=False
    )
    career_objectives: Mapped[str] = mapped_column(Text, default="", nullable=False)
    onboarding_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="profile")
    target_career: Mapped["CareerPath | None"] = relationship(back_populates="student_profiles")
