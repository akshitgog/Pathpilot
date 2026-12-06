"""Career prep models: DSA tracker, internships/hackathons opportunities, and company profiles."""

from datetime import datetime
from typing import TYPE_CHECKING, Any
import uuid

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import UUID_PK, JSONBType, TextArrayType, utc_now

if TYPE_CHECKING:
    from app.models.user import User


class DsaTopic(Base):
    __tablename__ = "dsa_topics"

    id: Mapped[UUID_PK]
    slug: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    order_index: Mapped[int] = mapped_column(SmallInteger, default=0, nullable=False)
    prerequisite_topic_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("dsa_topics.id", ondelete="SET NULL"), nullable=True
    )
    practice_guide_url: Mapped[str | None] = mapped_column(Text, nullable=True)

    problems: Mapped[list["DsaProblem"]] = relationship(
        back_populates="topic", cascade="all, delete-orphan"
    )


class DsaProblem(Base):
    __tablename__ = "dsa_problems"
    __table_args__ = (
        CheckConstraint("difficulty IN ('easy', 'medium', 'hard')", name="ck_dsa_problems_diff"),
    )

    id: Mapped[UUID_PK]
    topic_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("dsa_topics.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    difficulty: Mapped[str] = mapped_column(String(16), default="easy", nullable=False)
    platform_name: Mapped[str] = mapped_column(String(60), default="LeetCode", nullable=False)
    external_url: Mapped[str] = mapped_column(Text, nullable=False)
    is_core_sheet: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    topic: Mapped["DsaTopic"] = relationship(back_populates="problems")


class StudentDsaProgress(Base):
    __tablename__ = "student_dsa_progress"
    __table_args__ = (
        UniqueConstraint("user_id", "problem_id", name="uq_student_dsa_user_problem"),
        CheckConstraint("status IN ('todo', 'solved', 'revisit')", name="ck_student_dsa_status"),
    )

    id: Mapped[UUID_PK]
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    problem_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("dsa_problems.id", ondelete="CASCADE"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(16), default="todo", nullable=False)
    solved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    user: Mapped["User"] = relationship(back_populates="student_dsa_progress")
    problem: Mapped["DsaProblem"] = relationship()


class Opportunity(Base):
    __tablename__ = "opportunities"
    __table_args__ = (
        CheckConstraint(
            "opportunity_type IN ('internship_guide', 'hackathon_guide', 'external_listing')",
            name="ck_opportunities_type",
        ),
        CheckConstraint("target_semester_min BETWEEN 1 AND 8", name="ck_opportunities_sem_min"),
    )

    id: Mapped[UUID_PK]
    opportunity_type: Mapped[str] = mapped_column(String(30), nullable=False)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    target_semester_min: Mapped[int] = mapped_column(SmallInteger, default=1, nullable=False)
    required_skill_ids: Mapped[list[str]] = mapped_column(
        TextArrayType, default=list, nullable=False
    )
    checklist_json: Mapped[Any] = mapped_column(JSONBType, default=list, nullable=False)
    external_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_external: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    last_verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )


class StudentOpportunityProgress(Base):
    __tablename__ = "student_opportunity_progress"
    __table_args__ = (
        UniqueConstraint(
            "user_id", "opportunity_id", name="uq_student_opportunity_user_opp"
        ),
        CheckConstraint(
            "status IN ('saved', 'preparing', 'applied', 'completed')",
            name="ck_student_opportunity_status",
        ),
    )

    id: Mapped[UUID_PK]
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    opportunity_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("opportunities.id", ondelete="CASCADE"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(20), default="saved", nullable=False)
    checklist_state: Mapped[Any] = mapped_column(JSONBType, default=dict, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="student_opportunity_progress")
    opportunity: Mapped["Opportunity"] = relationship()


class CompanyProfile(Base):
    __tablename__ = "company_profiles"
    __table_args__ = (
        CheckConstraint(
            "data_confidence IN ('sourced', 'approximate_subject_to_change')",
            name="ck_company_profiles_confidence",
        ),
    )

    id: Mapped[UUID_PK]
    slug: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    role_focus: Mapped[str] = mapped_column(String(120), default="SDE", nullable=False)
    eligibility_summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    hiring_stages_json: Mapped[Any] = mapped_column(JSONBType, default=list, nullable=False)
    frequent_topics: Mapped[list[str]] = mapped_column(
        TextArrayType, default=list, nullable=False
    )
    source_attribution: Mapped[str] = mapped_column(
        String(200), default="Public career pages & campus hiring reports", nullable=False
    )
    data_confidence: Mapped[str] = mapped_column(
        String(40), default="approximate_subject_to_change", nullable=False
    )
    last_verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )


class StudentCompanyPrep(Base):
    __tablename__ = "student_company_prep"
    __table_args__ = (
        UniqueConstraint("user_id", "company_id", name="uq_student_company_user_company"),
        CheckConstraint(
            "readiness_status IN ('exploring', 'preparing', 'ready')",
            name="ck_student_company_readiness",
        ),
    )

    id: Mapped[UUID_PK]
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    company_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("company_profiles.id", ondelete="CASCADE"), nullable=False
    )
    readiness_status: Mapped[str] = mapped_column(String(20), default="exploring", nullable=False)
    checklist_state: Mapped[Any] = mapped_column(JSONBType, default=dict, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="student_company_prep")
    company: Mapped["CompanyProfile"] = relationship()
