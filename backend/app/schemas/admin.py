"""Pydantic v2 DTOs for Admin Console management, AI config, metrics, and catalog CRUD."""

from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

RoutingMode = Literal["cloud_auto", "local_ollama", "deterministic_only"]
ResourceType = Literal["documentation", "course", "video", "article", "practice", "book"]
DifficultyLevel = Literal["beginner", "intermediate", "advanced"]
DataConfidence = Literal["sourced", "approximate_subject_to_change"]


class AiProviderConfigRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ai_enabled: bool
    routing_mode: RoutingMode
    primary_model: str
    fallback_models: list[str] = Field(default_factory=list)
    max_context_turns: int
    updated_by: UUID | None = None
    updated_at: datetime


class AiProviderConfigUpdate(BaseModel):
    ai_enabled: bool | None = None
    routing_mode: RoutingMode | None = None
    primary_model: str | None = Field(default=None, min_length=1, max_length=100)
    fallback_models: list[str] | None = None
    max_context_turns: int | None = Field(default=None, ge=1, le=20)


class AiHealthResponse(BaseModel):
    litellm_reachable: bool
    routing_mode: RoutingMode
    ai_enabled: bool
    primary_model: str
    litellm_url: str
    detail: str | None = None
    config: AiProviderConfigRead


class AdminMetricsResponse(BaseModel):
    users_count: int
    profiles_count: int
    roadmaps_count: int
    completed_tasks_count: int
    roadmap_tasks_count: int
    resources_count: int
    projects_count: int
    companies_count: int
    careers_count: int
    skills_count: int


class AdminUserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    email: str
    role: str
    is_active: bool
    created_at: datetime
    updated_at: datetime


class AdminUserListResponse(BaseModel):
    items: list[AdminUserRead] = Field(default_factory=list)


class AdminDeleteResponse(BaseModel):
    deleted: bool = True
    id: UUID


class AdminUserUpdate(BaseModel):
    is_active: bool | None = None
    role: Literal["student", "admin"] | None = None
    reset_password: str | None = Field(default=None, min_length=8, max_length=128)


class AdminResourceCreate(BaseModel):
    skill_id: UUID
    title: str = Field(min_length=1, max_length=200)
    resource_type: ResourceType
    url: str = Field(min_length=1)
    provider_name: str = Field(default="", max_length=80)
    difficulty_level: DifficultyLevel = "beginner"
    is_free: bool = True
    is_active: bool = True


class AdminResourceUpdate(BaseModel):
    skill_id: UUID | None = None
    title: str | None = Field(default=None, min_length=1, max_length=200)
    resource_type: ResourceType | None = None
    url: str | None = Field(default=None, min_length=1)
    provider_name: str | None = Field(default=None, max_length=80)
    difficulty_level: DifficultyLevel | None = None
    is_free: bool | None = None
    is_active: bool | None = None


class AdminResourceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    skill_id: UUID
    title: str
    resource_type: str
    url: str
    provider_name: str
    difficulty_level: str
    is_free: bool
    last_checked_at: datetime | None = None
    is_active: bool


class AdminProjectCreate(BaseModel):
    title: str = Field(min_length=1, max_length=180)
    description: str = ""
    difficulty: DifficultyLevel = "beginner"
    category: str = Field(default="", max_length=60)
    technology_stack: list[str] = Field(default_factory=list)
    expected_outcome: str = ""
    learning_objectives: list[str] = Field(default_factory=list)
    career_id: UUID | None = None
    skill_ids: list[UUID] = Field(default_factory=list)


class AdminProjectUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=180)
    description: str | None = None
    difficulty: DifficultyLevel | None = None
    category: str | None = Field(default=None, max_length=60)
    technology_stack: list[str] | None = None
    expected_outcome: str | None = None
    learning_objectives: list[str] | None = None
    career_id: UUID | None = None
    skill_ids: list[UUID] | None = None


class AdminProjectRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    description: str
    difficulty: str
    category: str
    technology_stack: list[str] = Field(default_factory=list)
    expected_outcome: str
    learning_objectives: list[str] = Field(default_factory=list)
    career_id: UUID | None = None
    skill_ids: list[UUID] = Field(default_factory=list)


class AdminCompanyCreate(BaseModel):
    slug: str = Field(min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=120)
    role_focus: str = Field(default="SDE", max_length=120)
    eligibility_summary: str = ""
    hiring_stages_json: list[Any] = Field(default_factory=list)
    frequent_topics: list[str] = Field(default_factory=list)
    source_attribution: str = Field(
        default="Public career pages & campus hiring reports", max_length=200
    )
    data_confidence: DataConfidence = "approximate_subject_to_change"


class AdminCompanyUpdate(BaseModel):
    slug: str | None = Field(default=None, min_length=1, max_length=64)
    name: str | None = Field(default=None, min_length=1, max_length=120)
    role_focus: str | None = Field(default=None, max_length=120)
    eligibility_summary: str | None = None
    hiring_stages_json: list[Any] | None = None
    frequent_topics: list[str] | None = None
    source_attribution: str | None = Field(default=None, max_length=200)
    data_confidence: DataConfidence | None = None


class AdminCompanyRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    slug: str
    name: str
    role_focus: str
    eligibility_summary: str
    hiring_stages_json: list[Any] = Field(default_factory=list)
    frequent_topics: list[str] = Field(default_factory=list)
    source_attribution: str
    data_confidence: str
    last_verified_at: datetime | None = None


class AdminCareerCreate(BaseModel):
    slug: str = Field(min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=120)
    description: str = ""
    typical_roles: list[str] = Field(default_factory=list)
    is_active: bool = True


class AdminCareerUpdate(BaseModel):
    slug: str | None = Field(default=None, min_length=1, max_length=64)
    name: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = None
    typical_roles: list[str] | None = None
    is_active: bool | None = None
