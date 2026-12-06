"""Student skill proficiencies and diagnostic/verification assessment ORM models."""

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING, Any
import uuid

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Numeric,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import UUID_PK, JSONBType, utc_now

if TYPE_CHECKING:
    from app.models.taxonomy import Skill
    from app.models.user import User


class StudentSkill(Base):
    __tablename__ = "student_skills"
    __table_args__ = (
        UniqueConstraint("user_id", "skill_id", name="uq_student_skills_user_skill"),
        CheckConstraint("proficiency_level BETWEEN 0 AND 100", name="ck_student_skills_prof"),
        CheckConstraint(
            "assessment_status IN ('not_assessed', 'self_reported', 'verified_quiz')",
            name="ck_student_skills_status",
        ),
    )

    id: Mapped[UUID_PK]
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    skill_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("skills.id", ondelete="CASCADE"), index=True, nullable=False
    )
    proficiency_level: Mapped[int] = mapped_column(SmallInteger, default=0, nullable=False)
    assessment_status: Mapped[str] = mapped_column(
        String(20), default="not_assessed", nullable=False
    )
    last_verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="student_skills")
    skill: Mapped["Skill"] = relationship()


class Assessment(Base):
    __tablename__ = "assessments"
    __table_args__ = (
        CheckConstraint(
            "assessment_type IN ('onboarding_diagnostic', 'skill_verification')",
            name="ck_assessments_type",
        ),
    )

    id: Mapped[UUID_PK]
    slug: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    assessment_type: Mapped[str] = mapped_column(String(30), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    questions: Mapped[list["AssessmentQuestion"]] = relationship(
        back_populates="assessment",
        order_by="AssessmentQuestion.order_index",
        cascade="all, delete-orphan",
    )
    attempts: Mapped[list["AssessmentAttempt"]] = relationship(
        back_populates="assessment", cascade="all, delete-orphan"
    )


class AssessmentQuestion(Base):
    __tablename__ = "assessment_questions"
    __table_args__ = (
        CheckConstraint(
            "question_type IN ('mcq', 'multi_select', 'self_rating')",
            name="ck_assessment_questions_type",
        ),
        CheckConstraint(
            "difficulty IN ('beginner', 'intermediate', 'advanced')",
            name="ck_assessment_questions_diff",
        ),
    )

    id: Mapped[UUID_PK]
    assessment_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("assessments.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    skill_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("skills.id", ondelete="CASCADE"), index=True, nullable=False
    )
    question_type: Mapped[str] = mapped_column(String(20), nullable=False)
    prompt: Mapped[str] = mapped_column(Text, nullable=False)
    options_json: Mapped[Any] = mapped_column(JSONBType, default=list, nullable=False)
    correct_answer_json: Mapped[Any] = mapped_column(JSONBType, default=dict, nullable=False)
    difficulty: Mapped[str] = mapped_column(String(20), default="beginner", nullable=False)
    weight: Mapped[Decimal] = mapped_column(Numeric(4, 2), default=Decimal("1.00"), nullable=False)
    order_index: Mapped[int] = mapped_column(SmallInteger, default=0, nullable=False)

    assessment: Mapped["Assessment"] = relationship(back_populates="questions")
    skill: Mapped["Skill"] = relationship()


class AssessmentAttempt(Base):
    __tablename__ = "assessment_attempts"

    id: Mapped[UUID_PK]
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    assessment_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("assessments.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    score_percent: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    user: Mapped["User"] = relationship(back_populates="assessment_attempts")
    assessment: Mapped["Assessment"] = relationship(back_populates="attempts")
    responses: Mapped[list["AssessmentResponse"]] = relationship(
        back_populates="attempt", cascade="all, delete-orphan"
    )


class AssessmentResponse(Base):
    __tablename__ = "assessment_responses"
    __table_args__ = (
        UniqueConstraint(
            "attempt_id", "question_id", name="uq_assessment_responses_attempt_question"
        ),
    )

    id: Mapped[UUID_PK]
    attempt_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("assessment_attempts.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    question_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("assessment_questions.id", ondelete="CASCADE"),
        nullable=False,
    )
    response_json: Mapped[Any] = mapped_column(JSONBType, default=dict, nullable=False)
    earned_score: Mapped[Decimal] = mapped_column(
        Numeric(5, 2), default=Decimal("0.00"), nullable=False
    )

    attempt: Mapped["AssessmentAttempt"] = relationship(back_populates="responses")
    question: Mapped["AssessmentQuestion"] = relationship()
