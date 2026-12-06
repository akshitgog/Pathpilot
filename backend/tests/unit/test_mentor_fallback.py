"""Unit tests for PII-stripped MentorContextBuilder, LiteLLM failover, and fallback."""

import json
import uuid

import httpx
import pytest
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.assessment import StudentSkill
from app.models.mentor import AiChatMessage, AiChatSession, AiProviderConfig
from app.models.taxonomy import CareerPath, CareerSkill, Skill
from app.models.user import StudentProfile, User
from app.schemas.mentor import MentorMessageCreate
from app.services import mentor_service
from app.services.mentor_service import (
    DeterministicMentorFallback,
    MentorContextBuilder,
)


def _seed_student_with_pii(db: Session) -> tuple[User, AiChatSession]:
    skill = Skill(slug="python", name="Python", category="programming", description="Python")
    career = CareerPath(
        slug="backend",
        name="Backend Developer",
        description="APIs and DBs",
        typical_roles=["Backend Engineer"],
        is_active=True,
    )
    db.add_all([skill, career])
    db.flush()

    db.add(
        CareerSkill(
            career_id=career.id,
            skill_id=skill.id,
            required_level=80,
            priority_weight=0.8,
            is_mandatory=True,
        )
    )

    user = User(
        name="Riya SecretName",
        email="riya.private@iitb.ac.in",
        password_hash=hash_password("Password123"),
        role="student",
        is_active=True,
    )
    db.add(user)
    db.flush()

    profile = StudentProfile(
        user_id=user.id,
        college="Secret Sensitive College Name",
        degree="B.Tech",
        branch="CSE",
        academic_year=2,
        current_semester=3,
        target_career_id=career.id,
        programming_experience="beginner",
        available_hours_per_week=12,
        preferred_learning_style="hands_on",
        career_objectives="Private personal objective string",
        onboarding_completed=True,
    )
    db.add(profile)

    db.add(
        StudentSkill(
            user_id=user.id,
            skill_id=skill.id,
            proficiency_level=30,
            assessment_status="verified_quiz",
        )
    )

    session = AiChatSession(user_id=user.id, title="Test Session")
    db.add(session)
    db.flush()

    # Add 8 prior turns to verify max_context_turns bounding
    for idx in range(8):
        db.add(
            AiChatMessage(
                session_id=session.id,
                sender="user" if idx % 2 == 0 else "assistant",
                content=f"Turn {idx}",
                provider_used="user" if idx % 2 == 0 else "deterministic",
                mode="llm" if idx % 2 == 0 else "deterministic_fallback",
            )
        )
    db.commit()
    return user, session


def test_mentor_context_strips_all_pii_and_bounds_turns(db_session: Session) -> None:
    user, session = _seed_student_with_pii(db_session)

    ctx = MentorContextBuilder.build(db_session, user, session.id, max_context_turns=6)
    outbound = MentorContextBuilder.build_messages(ctx, "What should I study next?")
    serialized = json.dumps(outbound)

    assert "Riya SecretName" not in serialized
    assert "riya.private@iitb.ac.in" not in serialized
    assert "Secret Sensitive College Name" not in serialized
    assert "Private personal objective string" not in serialized

    assert ctx["academic_year"] == 2
    assert ctx["current_semester"] == 3
    assert ctx["target_career_name"] == "Backend Developer"
    assert len(ctx["recent_turns"]) == 6

    casual_messages = MentorContextBuilder.build_messages(ctx, "hi")
    assert "STUDENT_CONTEXT_JSON" not in casual_messages[0]["content"]
    assert "STUDENT_STAGE=" in casual_messages[0]["content"]
    reply, refs = DeterministicMentorFallback.generate_reply(ctx, "hi")
    assert "What would you like help with today" in reply
    assert refs == []


@pytest.mark.anyio
async def test_litellm_failover_and_deterministic_fallback(
    db_session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    user, session = _seed_student_with_pii(db_session)
    db_session.add(
        AiProviderConfig(
            id=1,
            ai_enabled=True,
            routing_mode="cloud_auto",
            primary_model="gemini/gemini-3.5-flash-lite",
            fallback_models=["groq/openai/gpt-oss-20b", "openrouter/free"],
            max_context_turns=6,
        )
    )
    db_session.commit()

    called_models: list[str] = []

    class FailFirstThenSucceedClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def post(self, url, headers=None, json=None):
            model = json["model"]
            called_models.append(model)
            if len(called_models) == 1:
                return httpx.Response(429, request=httpx.Request("POST", url))
            return httpx.Response(
                200,
                request=httpx.Request("POST", url),
                json={
                    "model": model,
                    "choices": [
                        {"message": {"content": "Focus on Python APIs and SQL fundamentals."}}
                    ],
                },
            )

    monkeypatch.setattr(mentor_service.httpx, "AsyncClient", FailFirstThenSucceedClient)
    turn1 = await mentor_service.send_message(
        db_session,
        user,
        session.id,
        MentorMessageCreate(content="What should I focus on?"),
    )
    assert called_models == ["gemini/gemini-3.5-flash-lite", "groq/openai/gpt-oss-20b"]
    assert turn1.assistant_message.mode == "llm"
    assert turn1.assistant_message.provider_used == "groq/openai/gpt-oss-20b"

    # Now simulate all providers timing out / returning 500 -> deterministic fallback
    class AlwaysFailClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def post(self, url, headers=None, json=None):
            raise httpx.ReadTimeout("timeout", request=httpx.Request("POST", url))

    monkeypatch.setattr(mentor_service.httpx, "AsyncClient", AlwaysFailClient)
    turn2 = await mentor_service.send_message(
        db_session,
        user,
        session.id,
        MentorMessageCreate(content="Which project should I build for backend?"),
    )
    assert turn2.assistant_message.mode == "deterministic_fallback"
    assert turn2.assistant_message.provider_used == "deterministic"
    assert "Backend Developer" in turn2.assistant_message.content
    assert len(turn2.assistant_message.grounded_refs) > 0


def test_deterministic_fallback_direct_output() -> None:
    ctx = {
        "academic_year": 1,
        "current_semester": 2,
        "programming_experience": "beginner",
        "available_hours_per_week": 10,
        "target_career_name": "Software Development Engineer",
        "top_skill_gaps": [
            {
                "skill_id": str(uuid.uuid4()),
                "skill_name": "Arrays & Strings",
                "required_level": 80,
                "current_level": None,
                "assessment_status": "not_assessed",
                "skill_gap": 80,
            }
        ],
        "top_unlocked_tasks": [
            {
                "task_id": str(uuid.uuid4()),
                "title": "Practice Loops & Functions",
                "semester": 1,
                "category": "fundamentals",
                "estimated_hours": 6,
                "priority_score": 0.9,
            }
        ],
        "recommended_resources": [],
    }
    reply, refs = DeterministicMentorFallback.generate_reply(
        ctx, "How should I prepare for my first internship?"
    )
    assert "Not Assessed" in reply
    assert "Practice Loops & Functions" in reply
    assert len(refs) == 2
