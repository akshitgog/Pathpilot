"""Pydantic v2 DTOs for diagnostic assessments, submissions, and skill results."""

from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

QuestionType = Literal["mcq", "multi_select", "self_rating"]


class AssessmentQuestionRead(BaseModel):
    """Public assessment question DTO (never exposes correct_answer_json)."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    skill_id: UUID
    skill_name: str
    question_type: QuestionType
    prompt: str
    options_json: Any
    difficulty: str
    weight: float
    order_index: int


class AssessmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    slug: str
    title: str
    description: str
    questions: list[AssessmentQuestionRead] = Field(default_factory=list)


class AssessmentResponseSubmission(BaseModel):
    question_id: UUID
    response_json: dict[str, Any]


class AssessmentSubmitRequest(BaseModel):
    responses: list[AssessmentResponseSubmission] = Field(min_length=1)


class SkillAssessmentResult(BaseModel):
    skill_id: UUID
    skill_name: str
    proficiency_level: int
    assessment_status: str
    earned_score: float | None = None
    max_score: float | None = None


class AssessmentResult(BaseModel):
    attempt_id: UUID
    score_percent: float
    skill_results: list[SkillAssessmentResult] = Field(default_factory=list)
