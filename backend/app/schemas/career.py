"""Pydantic v2 DTOs for career paths and required skill mappings."""

from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.schemas.skill import SkillRead


class CareerRequiredSkillRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    skill_id: UUID
    skill: SkillRead | None = None
    skill_name: str | None = None
    skill_slug: str | None = None
    category: str | None = None
    required_level: int
    priority_weight: float
    is_mandatory: bool

    @model_validator(mode="after")
    def _populate_skill_fields(self) -> "CareerRequiredSkillRead":
        if self.skill is not None:
            if self.skill_name is None:
                self.skill_name = self.skill.name
            if self.skill_slug is None:
                self.skill_slug = self.skill.slug
            if self.category is None:
                self.category = self.skill.category
        return self


class CareerPathRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    slug: str
    name: str
    description: str
    typical_roles: list[str] = Field(default_factory=list)
    required_skills: list[CareerRequiredSkillRead] = Field(default_factory=list)
