"""Pydantic v2 DTOs for the context-aware AI Mentor and deterministic fallback."""

from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class MentorSessionCreate(BaseModel):
    title: str | None = Field(default=None, max_length=160)

    @field_validator("title")
    @classmethod
    def _clean_title(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None


class MentorSessionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    title: str
    created_at: datetime
    updated_at: datetime


class MentorMessageCreate(BaseModel):
    content: str = Field(min_length=1, max_length=4000)

    @field_validator("content")
    @classmethod
    def _strip_content(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Message content cannot be blank")
        return cleaned


class MentorMessageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    session_id: UUID
    sender: Literal["user", "assistant"]
    content: str
    provider_used: str
    mode: Literal["llm", "deterministic_fallback"]
    grounded_refs: list[dict[str, Any]] = Field(default_factory=list)
    created_at: datetime


class MentorSessionMessagesResponse(BaseModel):
    session: MentorSessionRead
    messages: list[MentorMessageRead] = Field(default_factory=list)


class MentorSessionListResponse(BaseModel):
    items: list[MentorSessionRead] = Field(default_factory=list)


class MentorMessageTurnResponse(BaseModel):
    session_id: UUID
    user_message: MentorMessageRead
    assistant_message: MentorMessageRead
