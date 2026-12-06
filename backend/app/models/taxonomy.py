"""Career paths, skills, aliases, career-skill weights, and skill prerequisite DAG models."""

from decimal import Decimal
from typing import TYPE_CHECKING
import uuid

from sqlalchemy import (
    Boolean,
    CheckConstraint,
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
from app.models.base import UUID_PK, TextArrayType

if TYPE_CHECKING:
    from app.models.resources import LearningResource, Project
    from app.models.user import StudentProfile


class CareerPath(Base):
    __tablename__ = "career_paths"

    id: Mapped[UUID_PK]
    slug: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    typical_roles: Mapped[list[str]] = mapped_column(TextArrayType, default=list, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    career_skills: Mapped[list["CareerSkill"]] = relationship(
        back_populates="career", cascade="all, delete-orphan"
    )
    student_profiles: Mapped[list["StudentProfile"]] = relationship(back_populates="target_career")
    projects: Mapped[list["Project"]] = relationship(back_populates="career")


class Skill(Base):
    __tablename__ = "skills"
    __table_args__ = (
        CheckConstraint(
            "category IN ('programming', 'dsa', 'core_cs', 'web_dev', "
            "'data_ml', 'cloud_devops', 'security', 'career_soft')",
            name="ck_skills_category",
        ),
    )

    id: Mapped[UUID_PK]
    slug: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    category: Mapped[str] = mapped_column(String(30), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)

    aliases: Mapped[list["SkillAlias"]] = relationship(
        back_populates="skill", cascade="all, delete-orphan"
    )
    career_skills: Mapped[list["CareerSkill"]] = relationship(
        back_populates="skill", cascade="all, delete-orphan"
    )
    learning_resources: Mapped[list["LearningResource"]] = relationship(
        back_populates="skill", cascade="all, delete-orphan"
    )


class SkillAlias(Base):
    __tablename__ = "skill_aliases"

    id: Mapped[UUID_PK]
    skill_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("skills.id", ondelete="CASCADE"), index=True, nullable=False
    )
    alias: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)

    skill: Mapped["Skill"] = relationship(back_populates="aliases")


class CareerSkill(Base):
    __tablename__ = "career_skills"
    __table_args__ = (
        UniqueConstraint("career_id", "skill_id", name="uq_career_skills_career_skill"),
        CheckConstraint("required_level BETWEEN 1 AND 100", name="ck_career_skills_req_level"),
        CheckConstraint(
            "priority_weight >= 0 AND priority_weight <= 1", name="ck_career_skills_weight"
        ),
    )

    id: Mapped[UUID_PK]
    career_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("career_paths.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    skill_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("skills.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    required_level: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    priority_weight: Mapped[Decimal] = mapped_column(Numeric(4, 3), nullable=False)
    is_mandatory: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    career: Mapped["CareerPath"] = relationship(back_populates="career_skills")
    skill: Mapped["Skill"] = relationship(back_populates="career_skills")


class SkillPrerequisite(Base):
    __tablename__ = "skill_prerequisites"
    __table_args__ = (
        CheckConstraint("skill_id <> prerequisite_skill_id", name="ck_skill_prereq_not_self"),
    )

    skill_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True
    )
    prerequisite_skill_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True
    )
