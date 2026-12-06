"""Context-aware AI Mentor service with strict PII stripping and deterministic fallback."""

import json
import re
from typing import Any
from uuid import UUID

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.config import get_settings
from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.base import utc_now
from app.models.mentor import AiChatMessage, AiChatSession, AiProviderConfig
from app.models.resources import LearningResource
from app.models.roadmap import RoadmapTask, StudentProgress
from app.models.taxonomy import CareerPath, CareerSkill
from app.models.user import StudentProfile, User
from app.schemas.mentor import (
    MentorMessageCreate,
    MentorMessageRead,
    MentorMessageTurnResponse,
    MentorSessionCreate,
    MentorSessionListResponse,
    MentorSessionMessagesResponse,
    MentorSessionRead,
)
from app.services import roadmap_service


def _get_or_create_ai_config(db: Session) -> AiProviderConfig:
    config = db.get(AiProviderConfig, 1)
    if config is None:
        config = AiProviderConfig(
            id=1,
            ai_enabled=True,
            routing_mode="cloud_auto",
            primary_model="gemini/gemini-3.5-flash-lite",
            fallback_models=[
                "groq/openai/gpt-oss-20b",
                "groq/qwen/qwen3.8-27b",
                "openrouter/free",
            ],
            max_context_turns=6,
        )
        db.add(config)
        db.commit()
        db.refresh(config)
    return config


_CASUAL_PATTERNS = re.compile(
    r"^(hi+|hello+|hey+|yo+|hola|namaste|sup|good\s+(morning|afternoon|evening)|"
    r"how\s+are\s+you\??|thanks?(\s+you)?|ok(ay)?|cool|nice|bye|got\s+it)[!.?\s]*$",
    re.IGNORECASE,
)


def _is_casual_greeting(text: str) -> bool:
    stripped = text.strip()
    return bool(stripped and len(stripped) <= 40 and _CASUAL_PATTERNS.match(stripped))


class MentorContextBuilder:
    """Builds a compact, strictly PII-stripped context payload for LLM and fallback calls."""

    @staticmethod
    def build(
        db: Session,
        user: User,
        session_id: UUID,
        *,
        max_context_turns: int = 6,
    ) -> dict[str, Any]:
        # Intentionally exclude user.name, user.email, profile.college,
        # profile.career_objectives, and student_progress.notes.
        profile = db.scalar(
            select(StudentProfile)
            .where(StudentProfile.user_id == user.id)
            .options(
                selectinload(StudentProfile.target_career)
                .selectinload(CareerPath.career_skills)
                .selectinload(CareerSkill.skill)
            )
        )

        academic_year = profile.academic_year if profile else 1
        current_semester = profile.current_semester if profile else 1
        programming_experience = profile.programming_experience if profile else "beginner"
        available_hours_per_week = profile.available_hours_per_week if profile else 10
        target_career_name = (
            profile.target_career.name
            if profile and profile.target_career
            else "Undeclared Tech Track"
        )

        top_skill_gaps: list[dict[str, Any]] = []
        top_unlocked_tasks: list[dict[str, Any]] = []
        gap_skill_ids: list[UUID] = []

        if profile is not None and profile.target_career_id is not None:
            try:
                analysis = roadmap_service.get_skill_analysis(db, user)
                prioritized_gaps = [
                    s for s in analysis.skills if s.skill_gap > 0 or s.needs_assessment
                ][:5]
                if not prioritized_gaps:
                    prioritized_gaps = analysis.skills[:5]
                for item in prioritized_gaps:
                    gap_skill_ids.append(item.skill_id)
                    top_skill_gaps.append(
                        {
                            "skill_id": str(item.skill_id),
                            "skill_name": item.skill_name,
                            "required_level": item.required_level,
                            "current_level": item.current_level,
                            "assessment_status": item.assessment_status,
                            "skill_gap": item.skill_gap,
                        }
                    )
            except Exception:
                top_skill_gaps = []

            try:
                _, _, next_actions, _ = roadmap_service.get_current_roadmap_bundle(db, user)
                for action in next_actions[:5]:
                    top_unlocked_tasks.append(
                        {
                            "task_id": str(action.task_id),
                            "title": action.title,
                            "semester": action.semester,
                            "category": action.category,
                            "estimated_hours": action.estimated_hours,
                            "priority_score": action.priority_score,
                        }
                    )
            except Exception:
                top_unlocked_tasks = []

        resource_query = select(LearningResource).where(LearningResource.is_active.is_(True))
        if gap_skill_ids:
            resource_query = resource_query.where(LearningResource.skill_id.in_(gap_skill_ids))
        resources = db.scalars(resource_query.limit(4)).all()
        recommended_resources = [
            {
                "id": str(res.id),
                "title": res.title,
                "resource_type": res.resource_type,
                "provider_name": res.provider_name,
                "url": res.url,
            }
            for res in resources
        ]

        turn_limit = max(1, min(20, int(max_context_turns)))
        recent_rows = list(
            db.scalars(
                select(AiChatMessage)
                .where(AiChatMessage.session_id == session_id)
                .order_by(AiChatMessage.created_at.desc())
                .limit(turn_limit)
            ).all()
        )
        recent_rows.reverse()
        recent_turns = [
            {
                "role": "assistant" if row.sender == "assistant" else "user",
                "content": row.content,
            }
            for row in recent_rows
        ]

        return {
            "academic_year": academic_year,
            "current_semester": current_semester,
            "programming_experience": programming_experience,
            "available_hours_per_week": available_hours_per_week,
            "target_career_name": target_career_name,
            "top_skill_gaps": top_skill_gaps,
            "top_unlocked_tasks": top_unlocked_tasks,
            "recommended_resources": recommended_resources,
            "recent_turns": recent_turns,
        }

    @staticmethod
    def build_messages(context: dict[str, Any], user_message: str) -> list[dict[str, str]]:
        is_casual = _is_casual_greeting(user_message)
        if is_casual:
            system_context: dict[str, Any] = {
                "academic_year": context["academic_year"],
                "current_semester": context["current_semester"],
                "target_career_name": context["target_career_name"],
            }
            system_prompt = (
                "You are PathPilot, an approachable senior B.Tech mentor. "
                "The student just sent a casual greeting or short check-in. "
                "Reply naturally in 1-3 friendly, concise sentences (for example, welcome them "
                "and ask what they want to work on today). Do NOT output tables, multi-step "
                "roadmaps, or unrequested study plans.\n\n"
                f"STUDENT_STAGE={json.dumps(system_context, ensure_ascii=True)}"
            )
        else:
            system_context = {
                "academic_year": context["academic_year"],
                "current_semester": context["current_semester"],
                "programming_experience": context["programming_experience"],
                "available_hours_per_week": context["available_hours_per_week"],
                "target_career_name": context["target_career_name"],
                "top_skill_gaps": context["top_skill_gaps"],
                "top_unlocked_tasks": context["top_unlocked_tasks"],
                "recommended_resources": context["recommended_resources"],
            }
            system_prompt = (
                "You are PathPilot, a practical, friendly B.Tech academic and career mentor "
                "acting like an experienced college senior. Match your answer length and structure "
                "to what the student actually asked—answer direct questions directly without dumping "
                "an entire syllabus unless they ask for a plan. Keep recommendations beginner-friendly, "
                "prerequisite-aware, and grounded strictly in the student's anonymized academic "
                "context below. Never invent completed skills, external links, or unverified facts.\n\n"
                f"STUDENT_CONTEXT_JSON={json.dumps(system_context, ensure_ascii=True)}"
            )
        messages: list[dict[str, str]] = [{"role": "system", "content": system_prompt}]
        for turn in context.get("recent_turns", []):
            messages.append({"role": turn["role"], "content": turn["content"]})
        messages.append({"role": "user", "content": user_message})
        return messages


def _extract_grounded_refs(context: dict[str, Any]) -> list[dict[str, Any]]:
    refs: list[dict[str, Any]] = []
    for task in context.get("top_unlocked_tasks", [])[:3]:
        refs.append(
            {
                "type": "roadmap_task",
                "id": task["task_id"],
                "title": task["title"],
                "detail": f"Semester {task['semester']} · {task['estimated_hours']}h",
            }
        )
    for gap in context.get("top_skill_gaps", [])[:3]:
        level_label = (
            "Not Assessed"
            if gap["assessment_status"] == "not_assessed" or gap["current_level"] is None
            else f"{gap['current_level']}%"
        )
        refs.append(
            {
                "type": "skill_gap",
                "id": gap["skill_id"],
                "title": gap["skill_name"],
                "detail": f"{level_label} / target {gap['required_level']}%",
            }
        )
    for res in context.get("recommended_resources", [])[:2]:
        refs.append(
            {
                "type": "learning_resource",
                "id": res["id"],
                "title": res["title"],
                "detail": res["provider_name"] or res["resource_type"],
            }
        )
    return refs


class DeterministicMentorFallback:
    """Always-available offline grounded mentor when LLM providers are disabled or unreachable."""

    @staticmethod
    def generate_reply(
        context: dict[str, Any],
        user_message: str,
    ) -> tuple[str, list[dict[str, Any]]]:
        year = context["academic_year"]
        sem = context["current_semester"]
        career = context["target_career_name"]
        hours = context["available_hours_per_week"]
        gaps = context.get("top_skill_gaps", [])
        tasks = context.get("top_unlocked_tasks", [])
        resources = context.get("recommended_resources", [])

        q_lower = user_message.lower()
        if _is_casual_greeting(user_message):
            next_hint = (
                f" Your top unlocked task right now is **{tasks[0]['title']}**."
                if tasks
                else ""
            )
            return (
                f"Hey! I'm here to help with your Year {year} (Semester {sem}) **{career}** "
                f"journey.{next_hint} What would you like help with today—roadmap tasks, DSA, "
                "projects, or internship prep?",
                [],
            )

        lines: list[str] = [
            f"Based on your current stage (Year {year}, Semester {sem}) targeting **{career}** "
            f"with **{hours} hrs/week** of study capacity:"
        ]

        if "project" in q_lower:
            lines.append(
                "\n**Project Focus:** Pick a scope you can finish cleanly inside 2–4 weeks, "
                "document the architecture in your README, and align it with your highest skill gaps."
            )
        elif "interview" in q_lower or "placement" in q_lower:
            lines.append(
                "\n**Interview & Placement Focus:** Balance core DSA problem solving with CS "
                "fundamentals (OOP, DBMS, OS, Networks) and 1–2 well-explained portfolio projects."
            )
        elif "internship" in q_lower:
            lines.append(
                "\n**Internship Readiness:** Complete prerequisite fundamentals first, build one "
                "deployed project, and prepare a concise 1-page technical resume."
            )

        if tasks:
            lines.append("\n**Top Unlocked Next Tasks:**")
            for t in tasks[:3]:
                lines.append(
                    f"- **Sem {t['semester']} · {t['title']}** ({t['category']}, ~{t['estimated_hours']}h)"
                )
        else:
            lines.append(
                "\n**Next Step:** Select or update your target career goal in your profile to "
                "generate personalized unlocked roadmap tasks."
            )

        if gaps:
            lines.append("\n**Priority Skill Gaps to Address:**")
            for g in gaps[:3]:
                if g["assessment_status"] == "not_assessed" or g["current_level"] is None:
                    lines.append(
                        f"- **{g['skill_name']}**: Not Assessed yet (target {g['required_level']}%)"
                    )
                else:
                    lines.append(
                        f"- **{g['skill_name']}**: Currently {g['current_level']}% vs target "
                        f"{g['required_level']}% (gap {g['skill_gap']}%)"
                    )

        if resources:
            lines.append("\n**Suggested Free Resources:**")
            for r in resources[:3]:
                provider = f" ({r['provider_name']})" if r["provider_name"] else ""
                lines.append(f"- {r['title']}{provider} — {r['url']}")

        return "\n".join(lines), _extract_grounded_refs(context)


def _resolve_model_candidates(config: AiProviderConfig) -> list[str]:
    ordered: list[str] = []
    if config.routing_mode == "local_ollama":
        if "ollama" in config.primary_model.lower():
            ordered.append(config.primary_model)
        else:
            ordered.append("ollama_chat/qwen2.5:3b")
            ordered.append(config.primary_model)
    else:
        ordered.append(config.primary_model)

    for model_name in config.fallback_models or []:
        if model_name and model_name not in ordered:
            ordered.append(model_name)
    return ordered


async def _call_litellm_with_failover(
    config: AiProviderConfig,
    messages: list[dict[str, str]],
) -> tuple[str | None, str]:
    """Attempt LiteLLM chat completions across configured models; return (text, provider_used)."""
    settings = get_settings()
    if not config.ai_enabled or config.routing_mode == "deterministic_only":
        return None, "deterministic"

    base_url = settings.LITELLM_URL.strip().rstrip("/")
    if not base_url:
        return None, "deterministic"

    headers = {"Content-Type": "application/json"}
    if settings.LITELLM_MASTER_KEY.strip():
        headers["Authorization"] = f"Bearer {settings.LITELLM_MASTER_KEY.strip()}"

    candidates = _resolve_model_candidates(config)
    timeout = httpx.Timeout(settings.LITELLM_TIMEOUT_SECONDS)

    async with httpx.AsyncClient(timeout=timeout) as client:
        for model_name in candidates:
            try:
                response = await client.post(
                    f"{base_url}/v1/chat/completions",
                    headers=headers,
                    json={
                        "model": model_name,
                        "messages": messages,
                        "max_tokens": 1800,
                        "reasoning_effort": "low",
                        "temperature": 0.4,
                    },
                )
                if response.status_code >= 400:
                    continue
                payload = response.json()
                choices = payload.get("choices") or []
                if not choices:
                    continue
                content = (choices[0].get("message") or {}).get("content")
                if isinstance(content, str) and content.strip():
                    used_model = payload.get("model") or model_name
                    return content.strip(), str(used_model)
            except (httpx.HTTPError, ValueError, KeyError, TypeError):
                continue

    return None, "deterministic"


def _get_owned_session(db: Session, user: User, session_id: UUID) -> AiChatSession:
    session = db.get(AiChatSession, session_id)
    if session is None:
        raise NotFoundError("Mentor chat session not found")
    if session.user_id != user.id:
        raise ForbiddenError("You do not have access to this mentor session")
    return session


def list_sessions(db: Session, user: User) -> MentorSessionListResponse:
    sessions = db.scalars(
        select(AiChatSession)
        .where(AiChatSession.user_id == user.id)
        .order_by(AiChatSession.updated_at.desc())
    ).all()
    return MentorSessionListResponse(
        items=[MentorSessionRead.model_validate(s) for s in sessions]
    )


def create_session(
    db: Session,
    user: User,
    payload: MentorSessionCreate | None = None,
) -> MentorSessionRead:
    title = payload.title if payload and payload.title else "Mentor Session"
    session = AiChatSession(user_id=user.id, title=title)
    db.add(session)
    db.commit()
    db.refresh(session)
    return MentorSessionRead.model_validate(session)


def get_session_messages(
    db: Session,
    user: User,
    session_id: UUID,
) -> MentorSessionMessagesResponse:
    session = _get_owned_session(db, user, session_id)
    messages = db.scalars(
        select(AiChatMessage)
        .where(AiChatMessage.session_id == session.id)
        .order_by(AiChatMessage.created_at.asc())
    ).all()
    return MentorSessionMessagesResponse(
        session=MentorSessionRead.model_validate(session),
        messages=[MentorMessageRead.model_validate(m) for m in messages],
    )


def delete_session(
    db: Session,
    user: User,
    session_id: UUID,
) -> dict[str, bool]:
    session = _get_owned_session(db, user, session_id)
    db.delete(session)
    db.commit()
    return {"deleted": True}


async def send_message(
    db: Session,
    user: User,
    session_id: UUID,
    payload: MentorMessageCreate,
) -> MentorMessageTurnResponse:
    session = _get_owned_session(db, user, session_id)
    config = _get_or_create_ai_config(db)

    # Build PII-stripped context BEFORE persisting the new user turn so recent_turns
    # reflects prior history cleanly without duplicating the current prompt.
    context = MentorContextBuilder.build(
        db,
        user,
        session.id,
        max_context_turns=config.max_context_turns,
    )
    outbound_messages = MentorContextBuilder.build_messages(context, payload.content)

    user_msg = AiChatMessage(
        session_id=session.id,
        sender="user",
        content=payload.content,
        provider_used="user",
        mode="llm",
        grounded_refs=[],
    )
    db.add(user_msg)
    db.flush()

    llm_reply, provider_used = await _call_litellm_with_failover(config, outbound_messages)
    grounded_refs = [] if _is_casual_greeting(payload.content) else _extract_grounded_refs(context)

    if llm_reply is not None:
        assistant_content = llm_reply
        mode = "llm"
    else:
        assistant_content, grounded_refs = DeterministicMentorFallback.generate_reply(
            context, payload.content
        )
        provider_used = "deterministic"
        mode = "deterministic_fallback"

    assistant_msg = AiChatMessage(
        session_id=session.id,
        sender="assistant",
        content=assistant_content,
        provider_used=provider_used,
        mode=mode,
        grounded_refs=grounded_refs,
    )
    db.add(assistant_msg)
    session.updated_at = utc_now()
    if session.title == "Mentor Session":
        session.title = payload.content[:60].strip() or "Mentor Session"

    db.commit()
    db.refresh(user_msg)
    db.refresh(assistant_msg)

    return MentorMessageTurnResponse(
        session_id=session.id,
        user_message=MentorMessageRead.model_validate(user_msg),
        assistant_message=MentorMessageRead.model_validate(assistant_msg),
    )
