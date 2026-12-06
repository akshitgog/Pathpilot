"""Pydantic v2 DTOs for student profiles."""

from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.schemas.career import CareerPathRead

ProgrammingExperience = Literal["none", "beginner", "intermediate", "advanced"]
LearningStyle = Literal["visual", "reading", "hands_on", "mixed"]


class StudentProfileRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    college: str | None = None
    degree: str
    branch: str | None = None
    academic_year: int
    current_semester: int
    target_career_id: UUID | None = None
    programming_experience: ProgrammingExperience
    available_hours_per_week: int
    preferred_learning_style: LearningStyle
    career_objectives: str | None = None
    onboarding_completed: bool
    target_career: CareerPathRead | None = None


class StudentProfileUpdate(BaseModel):
    college: str | None = Field(default=None, max_length=200)
    degree: str | None = Field(default=None, max_length=80)
    branch: str | None = Field(default=None, max_length=100)
    academic_year: int | None = Field(default=None, ge=1, le=4)
    current_semester: int | None = Field(default=None, ge=1, le=8)
    target_career_id: UUID | None = None
    programming_experience: ProgrammingExperience | None = None
    available_hours_per_week: int | None = Field(default=None, ge=1, le=80)
    preferred_learning_style: LearningStyle | None = None
    career_objectives: str | None = Field(default=None, max_length=2000)
    onboarding_completed: bool | None = None

    @model_validator(mode="after")
    def _validate_year_semester_pair(self) -> "StudentProfileUpdate":
        if self.academic_year is not None and self.current_semester is not None:
            valid_semesters = (
                (self.academic_year - 1) * 2 + 1,
                (self.academic_year - 1) * 2 + 2,
            )
            if self.current_semester not in valid_semesters:
                raise ValueError(
                    f"current_semester ({self.current_semester}) must be "
                    f"{valid_semesters[0]} or {valid_semesters[1]} for academic_year {self.academic_year}"
                )
        return self
