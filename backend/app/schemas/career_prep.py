"""Pydantic v2 DTOs for Phase 4 career preparation trackers."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

ResourceType = Literal["documentation", "course", "video", "article", "practice", "book"]
DifficultyLevel = Literal["beginner", "intermediate", "advanced"]
ProjectStatus = Literal["planned", "in_progress", "completed"]
DsaDifficulty = Literal["easy", "medium", "hard"]
DsaProblemStatus = Literal["todo", "solved", "revisit"]
OpportunityType = Literal["internship_guide", "hackathon_guide", "external_listing"]
OpportunityStatus = Literal["saved", "preparing", "applied", "completed"]
DataConfidence = Literal["sourced", "approximate_subject_to_change"]
CompanyReadinessStatus = Literal["exploring", "preparing", "ready"]


def _strip_optional_text(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = value.strip()
    return cleaned if cleaned else None


# ---------------------------------------------------------------------------
# Learning Resources
# ---------------------------------------------------------------------------


class LearningResourceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    skill_id: UUID
    skill_name: str
    skill_slug: str
    skill_category: str
    title: str
    resource_type: ResourceType
    url: str
    provider_name: str
    difficulty_level: DifficultyLevel
    is_free: bool
    is_active: bool
    last_checked_at: datetime | None = None
    recommended_for_student: bool = False


# ---------------------------------------------------------------------------
# Portfolio Projects
# ---------------------------------------------------------------------------


class ProjectSkillItem(BaseModel):
    skill_id: UUID
    skill_slug: str
    skill_name: str
    is_met: bool
    current_level: int | None = None


class ProjectRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    description: str
    difficulty: DifficultyLevel
    category: str
    technology_stack: list[str] = Field(default_factory=list)
    expected_outcome: str
    learning_objectives: list[str] = Field(default_factory=list)
    career_id: UUID | None = None
    career_slug: str | None = None
    career_name: str | None = None
    required_skills: list[ProjectSkillItem] = Field(default_factory=list)
    missing_skill_names: list[str] = Field(default_factory=list)
    all_skills_met: bool = False
    recommended_for_student: bool = False
    status: ProjectStatus | None = None
    repo_url: str | None = None
    notes: str | None = None
    updated_at: datetime | None = None


class ProjectStatusUpdateRequest(BaseModel):
    status: ProjectStatus
    repo_url: str | None = Field(default=None, max_length=500)
    notes: str | None = Field(default=None, max_length=2000)

    @field_validator("repo_url", "notes", mode="before")
    @classmethod
    def _clean_text(cls, value: str | None) -> str | None:
        return _strip_optional_text(value)


class StudentProjectRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    project_id: UUID
    status: ProjectStatus
    repo_url: str | None = None
    notes: str | None = None
    updated_at: datetime


# ---------------------------------------------------------------------------
# DSA Tracker
# ---------------------------------------------------------------------------


class DsaProblemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    topic_id: UUID
    title: str
    difficulty: DsaDifficulty
    platform_name: str
    external_url: str
    is_core_sheet: bool
    status: DsaProblemStatus = "todo"
    solved_at: datetime | None = None
    notes: str | None = None
    topic_solved_count: int | None = None
    topic_total_count: int | None = None


class DsaTopicRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    slug: str
    name: str
    order_index: int
    prerequisite_topic_id: UUID | None = None
    prerequisite_topic_slug: str | None = None
    prerequisite_topic_name: str | None = None
    prerequisite_met: bool = True
    practice_guide_url: str | None = None
    solved_count: int = 0
    revisit_count: int = 0
    total_count: int = 0
    problems: list[DsaProblemRead] = Field(default_factory=list)


class DsaProblemStatusUpdateRequest(BaseModel):
    status: DsaProblemStatus
    notes: str | None = Field(default=None, max_length=2000)

    @field_validator("notes", mode="before")
    @classmethod
    def _clean_notes(cls, value: str | None) -> str | None:
        return _strip_optional_text(value)


class DsaProblemStatusRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    problem_id: UUID
    topic_id: UUID
    status: DsaProblemStatus
    solved_at: datetime | None = None
    notes: str | None = None
    topic_solved_count: int = 0
    topic_total_count: int = 0


# ---------------------------------------------------------------------------
# Opportunities (Internships, Hackathons, External Listings)
# ---------------------------------------------------------------------------


class OpportunityChecklistItem(BaseModel):
    id: str
    label: str


class OpportunitySkillStatus(BaseModel):
    skill_id: UUID
    skill_slug: str
    skill_name: str
    is_met: bool
    current_level: int | None = None


class OpportunityRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    opportunity_type: OpportunityType
    title: str
    description: str
    target_semester_min: int
    required_skill_ids: list[str] = Field(default_factory=list)
    required_skill_names: list[str] = Field(default_factory=list)
    required_skills: list[OpportunitySkillStatus] = Field(default_factory=list)
    checklist_json: list[OpportunityChecklistItem] = Field(default_factory=list)
    external_url: str | None = None
    is_external: bool
    last_verified_at: datetime | None = None
    meets_semester_target: bool = True
    status: OpportunityStatus | None = None
    checklist_state: dict[str, bool] = Field(default_factory=dict)
    updated_at: datetime | None = None


class OpportunityProgressUpdateRequest(BaseModel):
    status: OpportunityStatus | None = None
    checklist_state: dict[str, bool] | None = None


class StudentOpportunityProgressRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    opportunity_id: UUID
    status: OpportunityStatus
    checklist_state: dict[str, bool] = Field(default_factory=dict)
    updated_at: datetime


# ---------------------------------------------------------------------------
# Company Placement Prep
# ---------------------------------------------------------------------------


class HiringStageItem(BaseModel):
    stage: int
    name: str
    details: str


class CompanyProfileRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    slug: str
    name: str
    role_focus: str
    eligibility_summary: str
    hiring_stages_json: list[HiringStageItem] = Field(default_factory=list)
    frequent_topics: list[str] = Field(default_factory=list)
    source_attribution: str
    data_confidence: DataConfidence
    last_verified_at: datetime | None = None
    readiness_status: CompanyReadinessStatus = "exploring"
    checklist_state: dict[str, bool] = Field(default_factory=dict)
    updated_at: datetime | None = None


class CompanyPrepUpdateRequest(BaseModel):
    readiness_status: CompanyReadinessStatus | None = None
    checklist_state: dict[str, bool] | None = None


class StudentCompanyPrepRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    company_id: UUID
    readiness_status: CompanyReadinessStatus
    checklist_state: dict[str, bool] = Field(default_factory=dict)
    updated_at: datetime
