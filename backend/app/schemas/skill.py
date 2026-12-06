"""Pydantic v2 DTOs for skills taxonomy."""

from uuid import UUID

from pydantic import BaseModel, ConfigDict


class SkillRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    slug: str
    name: str
    category: str
    description: str
