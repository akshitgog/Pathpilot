"""AI mentor sessions/messages, provider config, and explainability recommendation logs."""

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
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import UUID_PK, JSONBType, TextArrayType, utc_now

if TYPE_CHECKING:
    from app.models.roadmap import Roadmap
    from app.models.user import User


class AiChatSession(Base):
    __tablename__ = "ai_chat_sessions"

    id: Mapped[UUID_PK]
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    title: Mapped[str] = mapped_column(String(160), default="Mentor Session", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="ai_chat_sessions")
    messages: Mapped[list["AiChatMessage"]] = relationship(
        back_populates="session",
        order_by="AiChatMessage.created_at",
        cascade="all, delete-orphan",
    )


class AiChatMessage(Base):
    __tablename__ = "ai_chat_messages"
    __table_args__ = (
        CheckConstraint("sender IN ('user', 'assistant')", name="ck_ai_chat_messages_sender"),
        CheckConstraint(
            "mode IN ('llm', 'deterministic_fallback')", name="ck_ai_chat_messages_mode"
        ),
    )

    id: Mapped[UUID_PK]
    session_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ai_chat_sessions.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    sender: Mapped[str] = mapped_column(String(20), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    provider_used: Mapped[str] = mapped_column(
        String(80), default="deterministic", nullable=False
    )
    mode: Mapped[str] = mapped_column(
        String(30), default="deterministic_fallback", nullable=False
    )
    grounded_refs: Mapped[Any] = mapped_column(JSONBType, default=list, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    session: Mapped["AiChatSession"] = relationship(back_populates="messages")


class AiProviderConfig(Base):
    __tablename__ = "ai_provider_configs"
    __table_args__ = (
        CheckConstraint("id = 1", name="ck_ai_provider_configs_singleton"),
        CheckConstraint(
            "routing_mode IN ('cloud_auto', 'local_ollama', 'deterministic_only')",
            name="ck_ai_provider_configs_routing",
        ),
        CheckConstraint(
            "max_context_turns BETWEEN 1 AND 20",
            name="ck_ai_provider_configs_turns",
        ),
    )

    id: Mapped[int] = mapped_column(SmallInteger, primary_key=True, default=1)
    ai_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    routing_mode: Mapped[str] = mapped_column(String(30), default="cloud_auto", nullable=False)
    primary_model: Mapped[str] = mapped_column(
        String(100), default="gemini/gemini-3.5-flash-lite", nullable=False
    )
    fallback_models: Mapped[list[str]] = mapped_column(
        TextArrayType,
        default=lambda: ["groq/openai/gpt-oss-20b", "openrouter/free"],
        nullable=False,
    )
    max_context_turns: Mapped[int] = mapped_column(SmallInteger, default=6, nullable=False)
    updated_by: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )


class RecommendationLog(Base):
    __tablename__ = "recommendation_logs"
    __table_args__ = (
        CheckConstraint(
            "trigger_event IN ('onboarding', 'goal_change', 'task_completed', 'assessment_submitted')",
            name="ck_recommendation_logs_trigger",
        ),
    )

    id: Mapped[UUID_PK]
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    roadmap_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("roadmaps.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    trigger_event: Mapped[str] = mapped_column(String(40), nullable=False)
    top_recommendations: Mapped[Any] = mapped_column(JSONBType, default=list, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="recommendation_logs")
    roadmap: Mapped["Roadmap"] = relationship(back_populates="recommendation_logs")
