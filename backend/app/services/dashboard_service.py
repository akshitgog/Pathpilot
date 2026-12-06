"""Aggregated student dashboard service."""

from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.dashboard import DashboardResponse
from app.schemas.roadmap import RecommendedActionRead
from app.services import planner_service, profile_service, roadmap_service


def get_dashboard(db: Session, user: User) -> DashboardResponse:
    """Aggregate student profile, skill analysis, roadmap progress, and weekly plan."""
    profile = profile_service.get_my_profile(db, user)
    if profile.target_career_id is None:
        return DashboardResponse(
            profile=profile,
            roadmap_id=None,
            roadmap_version=None,
            overall_progress_percent=0.0,
            current_semester_progress_percent=0.0,
            career_readiness_percent=0.0,
            assessed_skills_count=0,
            not_assessed_skills_count=0,
            total_required_skills=0,
            completed_tasks_count=0,
            in_progress_tasks_count=0,
            needs_revision_tasks_count=0,
            total_tasks_count=0,
            semester_summaries=[],
            top_skill_gaps=[],
            next_actions=[],
            weekly_plan=None,
        )

    skill_analysis = roadmap_service.get_skill_analysis(db, user)
    _, roadmap_dto, next_actions, _ = roadmap_service.get_current_roadmap_bundle(db, user)
    weekly_plan = planner_service.get_weekly_plan(db, user)

    current_sem_summary = next(
        (s for s in roadmap_dto.semesters if s.semester == profile.current_semester),
        None,
    )
    current_sem_pct = (
        current_sem_summary.completion_percent if current_sem_summary is not None else 0.0
    )

    in_progress_count = sum(1 for t in roadmap_dto.tasks if t.status == "in_progress")
    needs_revision_count = sum(1 for t in roadmap_dto.tasks if t.status == "needs_revision")

    top_skill_gaps = [s for s in skill_analysis.skills if s.skill_gap > 0 or s.needs_assessment][:5]
    if not top_skill_gaps:
        top_skill_gaps = skill_analysis.skills[:5]

    return DashboardResponse(
        profile=profile,
        roadmap_id=roadmap_dto.id,
        roadmap_version=roadmap_dto.version,
        overall_progress_percent=roadmap_dto.overall_progress_percent,
        current_semester_progress_percent=current_sem_pct,
        career_readiness_percent=skill_analysis.overall_readiness_percent,
        assessed_skills_count=skill_analysis.assessed_skills_count,
        not_assessed_skills_count=skill_analysis.not_assessed_skills_count,
        total_required_skills=skill_analysis.total_required_skills,
        completed_tasks_count=roadmap_dto.completed_tasks,
        in_progress_tasks_count=in_progress_count,
        needs_revision_tasks_count=needs_revision_count,
        total_tasks_count=roadmap_dto.total_tasks,
        semester_summaries=roadmap_dto.semesters,
        top_skill_gaps=top_skill_gaps,
        next_actions=next_actions[:5] if isinstance(next_actions, list) else [],
        weekly_plan=weekly_plan,
    )
