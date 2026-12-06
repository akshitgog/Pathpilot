"""Skill-gap analysis, roadmap generation, task unlock evaluation, and progress tracking."""

from collections import defaultdict
from decimal import Decimal
import math
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.config import get_settings
from app.core.exceptions import BadRequestError, ConflictError, NotFoundError
from app.engine import (
    ScoringWeights,
    SkillRequirementInput,
    StudentProfileInput,
    StudentSkillInput,
    TaskTemplateInput,
    build_personalized_roadmap,
    compute_skill_analysis,
    compute_unlocked_and_next_actions,
)
from app.engine.roadmap_builder import RoadmapTaskStateInput
from app.models.assessment import StudentSkill
from app.models.base import utc_now
from app.models.mentor import RecommendationLog
from app.models.roadmap import (
    Roadmap,
    RoadmapTask,
    RoadmapTaskDependency,
    StudentProgress,
    TaskPrerequisite,
    TaskTemplate,
)
from app.models.taxonomy import CareerPath, CareerSkill, Skill, SkillPrerequisite
from app.models.user import StudentProfile, User
from app.schemas.roadmap import (
    RecommendedActionRead,
    RoadmapRead,
    RoadmapTaskPrerequisiteRead,
    RoadmapTaskRead,
    SemesterSummaryRead,
    TaskExplanationRead,
    TaskProgressStatus,
    TaskProgressUpdateRequest,
    TaskProgressUpdateResponse,
)
from app.schemas.skill_analysis import SkillAnalysisResponse, SkillGapItemRead


def _load_profile_with_career(db: Session, user_id: UUID) -> tuple[StudentProfile, CareerPath]:
    profile = db.scalar(
        select(StudentProfile)
        .where(StudentProfile.user_id == user_id)
        .options(
            selectinload(StudentProfile.target_career)
            .selectinload(CareerPath.career_skills)
            .selectinload(CareerSkill.skill)
        )
    )
    if profile is None or profile.target_career is None or not profile.target_career.is_active:
        raise BadRequestError(
            "Please select an active target career goal in your profile first."
        )
    return profile, profile.target_career


def _load_student_skills_map(db: Session, user_id: UUID) -> dict[UUID, StudentSkill]:
    rows = db.scalars(select(StudentSkill).where(StudentSkill.user_id == user_id)).all()
    return {row.skill_id: row for row in rows}


def _load_skill_prereqs(db: Session) -> tuple[list[tuple[UUID, UUID]], dict[UUID, str]]:
    skills = db.scalars(select(Skill)).all()
    skill_names = {s.id: s.name for s in skills}
    prereqs = db.scalars(select(SkillPrerequisite)).all()
    edges = [(p.skill_id, p.prerequisite_skill_id) for p in prereqs]
    return edges, skill_names


def get_skill_analysis(db: Session, user: User) -> SkillAnalysisResponse:
    """Compute skill-gap analysis for the student's target career without masking Not Assessed."""
    _, career = _load_profile_with_career(db, user.id)
    student_skills_map = _load_student_skills_map(db, user.id)
    skill_prereqs, skill_names = _load_skill_prereqs(db)

    requirements = [
        SkillRequirementInput(
            skill_id=cs.skill_id,
            skill_slug=cs.skill.slug if cs.skill else "",
            skill_name=cs.skill.name if cs.skill else "Unknown Skill",
            category=cs.skill.category if cs.skill else "programming",
            required_level=cs.required_level,
            priority_weight=float(cs.priority_weight),
            is_mandatory=cs.is_mandatory,
        )
        for cs in career.career_skills
    ]
    student_inputs = [
        StudentSkillInput(
            skill_id=ss.skill_id,
            proficiency_level=(
                None if ss.assessment_status == "not_assessed" else ss.proficiency_level
            ),
            assessment_status=ss.assessment_status,  # type: ignore[arg-type]
        )
        for ss in student_skills_map.values()
    ]

    result = compute_skill_analysis(
        requirements,
        student_inputs,
        skill_prereqs,
        skill_names=skill_names,
        career_id=career.id,
        career_slug=career.slug,
        career_name=career.name,
    )

    items = [
        SkillGapItemRead(
            skill_id=UUID(str(item.skill_id)),
            skill_slug=item.skill_slug,
            skill_name=item.skill_name,
            category=item.category,
            required_level=item.required_level,
            current_level=item.current_level,
            assessment_status=item.assessment_status,
            skill_gap=item.skill_gap,
            priority_weight=item.priority_weight,
            is_mandatory=item.is_mandatory,
            needs_assessment=item.needs_assessment,
            priority_bucket=item.priority_bucket,
            prerequisites_met=item.prerequisites_met,
            missing_prerequisites=list(item.missing_prerequisite_names),
            last_verified_at=(
                student_skills_map[UUID(str(item.skill_id))].last_verified_at
                if UUID(str(item.skill_id)) in student_skills_map
                else None
            ),
        )
        for item in result.items
    ]

    return SkillAnalysisResponse(
        career_id=career.id,
        career_name=career.name,
        overall_readiness_percent=result.overall_readiness_percent,
        assessed_skills_count=result.assessed_count,
        not_assessed_skills_count=result.not_assessed_count,
        total_required_skills=result.total_skills,
        skills=items,
    )


def _map_trigger_event(generation_reason: str) -> str:
    reason_lower = generation_reason.strip().lower()
    if reason_lower in {"onboarding", "goal_change", "task_completed", "assessment_submitted"}:
        return reason_lower
    if "goal" in reason_lower or "career" in reason_lower:
        return "goal_change"
    if "assessment" in reason_lower:
        return "assessment_submitted"
    return "onboarding"


def _build_task_explanation(
    task: RoadmapTask,
    prereq_titles: list[str],
    available_hours_per_week: int,
    career_skill_map: dict[UUID, CareerSkill],
    student_skills_map: dict[UUID, StudentSkill],
) -> TaskExplanationRead:
    skill_name = task.primary_skill.name if task.primary_skill else "General"
    if task.primary_skill_id and task.primary_skill_id in career_skill_map:
        req = career_skill_map[task.primary_skill_id]
        ss = student_skills_map.get(task.primary_skill_id)
        if ss is None or ss.assessment_status == "not_assessed":
            skill_developed = f"{skill_name} (Not Assessed -> target {req.required_level}%)"
        else:
            gap = max(0, req.required_level - ss.proficiency_level)
            skill_developed = (
                f"{skill_name} (Current {ss.proficiency_level}% -> target {req.required_level}%, gap {gap})"
                if gap > 0
                else f"{skill_name} (Target met at {ss.proficiency_level}% / {req.required_level}%)"
            )
    else:
        skill_developed = skill_name

    weeks = max(1, math.ceil(task.estimated_hours / max(1, available_hours_per_week)))
    estimated_effort = (
        f"{task.estimated_hours} hours (~{weeks} week{'s' if weeks != 1 else ''} "
        f"at {available_hours_per_week} hrs/week)"
    )

    return TaskExplanationRead(
        what_to_do=task.description or task.title,
        why_recommended=task.explanation_text or f"Builds {skill_name} for your roadmap.",
        skill_developed=skill_developed,
        prerequisites_needed=prereq_titles,
        estimated_effort=estimated_effort,
        what_next=task.next_step_text or "Advance to the next unlocked semester milestone.",
        score_breakdown={"priority_score": float(task.priority_score)},
    )


def _hydrate_roadmap_bundle(
    db: Session,
    roadmap: Roadmap,
    profile: StudentProfile,
) -> tuple[RoadmapRead, list[RecommendedActionRead], dict[UUID, bool]]:
    task_ids = [t.id for t in roadmap.tasks]
    progress_by_task: dict[UUID, StudentProgress] = {}
    deps: list[RoadmapTaskDependency] = []

    if task_ids:
        progress_rows = db.scalars(
            select(StudentProgress).where(
                StudentProgress.user_id == roadmap.user_id,
                StudentProgress.roadmap_task_id.in_(task_ids),
            )
        ).all()
        progress_by_task = {p.roadmap_task_id: p for p in progress_rows}

        deps = list(
            db.scalars(
                select(RoadmapTaskDependency).where(
                    RoadmapTaskDependency.task_id.in_(task_ids)
                )
            ).all()
        )

    tasks_by_id = {t.id: t for t in roadmap.tasks}
    prereq_ids_of: dict[UUID, list[UUID]] = defaultdict(list)
    for dep in deps:
        if dep.prerequisite_task_id in tasks_by_id:
            prereq_ids_of[dep.task_id].append(dep.prerequisite_task_id)

    state_inputs = [
        RoadmapTaskStateInput(
            id=t.id,
            title=t.title,
            semester=t.semester,
            category=t.category,
            difficulty=t.difficulty,
            estimated_hours=t.estimated_hours,
            priority_score=float(t.priority_score),
            is_mandatory=t.is_mandatory,
            primary_skill_id=t.primary_skill_id,
            status=(
                progress_by_task[t.id].status  # type: ignore[arg-type]
                if t.id in progress_by_task
                else "not_started"
            ),
            explanation_text=t.explanation_text,
            next_step_text=t.next_step_text,
            order_in_semester=t.order_in_semester,
        )
        for t in roadmap.tasks
    ]
    dep_edges = [(d.task_id, d.prerequisite_task_id) for d in deps]
    unlock_eval = compute_unlocked_and_next_actions(
        state_inputs,
        dep_edges,
        current_semester=profile.current_semester,
        limit=5,
    )
    unlocked_by_id = {
        UUID(tid_str): is_unlk for tid_str, is_unlk in unlock_eval.unlocked_map.items()
    }

    career_skill_map = (
        {cs.skill_id: cs for cs in roadmap.career.career_skills}
        if roadmap.career is not None
        else {}
    )
    student_skills_map = _load_student_skills_map(db, roadmap.user_id)

    task_dtos: list[RoadmapTaskRead] = []
    task_dto_by_id: dict[UUID, RoadmapTaskRead] = {}
    sem_stats: dict[int, dict[str, float | int]] = {
        sem: {
            "total": 0,
            "completed": 0,
            "in_progress": 0,
            "needs_revision": 0,
            "est_hours": 0,
            "logged_hours": 0.0,
        }
        for sem in range(1, 9)
    }

    for task in roadmap.tasks:
        prog = progress_by_task.get(task.id)
        status_val: TaskProgressStatus = (
            prog.status if prog is not None else "not_started"  # type: ignore[assignment]
        )
        logged_hrs = float(prog.logged_hours) if prog is not None else 0.0
        is_unlocked = unlocked_by_id.get(task.id, True)

        prereq_dtos: list[RoadmapTaskPrerequisiteRead] = []
        prereq_titles: list[str] = []
        for pid in prereq_ids_of.get(task.id, []):
            ptask = tasks_by_id[pid]
            pprog = progress_by_task.get(pid)
            pstatus: TaskProgressStatus = (
                pprog.status if pprog is not None else "not_started"  # type: ignore[assignment]
            )
            prereq_dtos.append(
                RoadmapTaskPrerequisiteRead(id=ptask.id, title=ptask.title, status=pstatus)
            )
            prereq_titles.append(ptask.title)

        explanation = _build_task_explanation(
            task,
            prereq_titles,
            profile.available_hours_per_week,
            career_skill_map,
            student_skills_map,
        )

        dto = RoadmapTaskRead(
            id=task.id,
            roadmap_id=roadmap.id,
            task_template_id=task.task_template_id,
            primary_skill_id=task.primary_skill_id,
            primary_skill_name=task.primary_skill.name if task.primary_skill else None,
            title=task.title,
            description=task.description,
            semester=task.semester,
            category=task.category,
            difficulty=task.difficulty,
            estimated_hours=task.estimated_hours,
            priority_score=float(task.priority_score),
            is_mandatory=task.is_mandatory,
            explanation_text=task.explanation_text,
            next_step_text=task.next_step_text,
            order_in_semester=task.order_in_semester,
            status=status_val,
            logged_hours=logged_hrs,
            notes=prog.notes if prog is not None else None,
            completion_date=prog.completion_date if prog is not None else None,
            updated_at=prog.updated_at if prog is not None else None,
            is_unlocked=is_unlocked,
            prerequisites=prereq_dtos,
            explanation=explanation,
        )
        task_dtos.append(dto)
        task_dto_by_id[task.id] = dto

        bucket = sem_stats[task.semester]
        bucket["total"] = int(bucket["total"]) + 1
        bucket["est_hours"] = int(bucket["est_hours"]) + task.estimated_hours
        bucket["logged_hours"] = float(bucket["logged_hours"]) + logged_hrs
        if status_val == "completed":
            bucket["completed"] = int(bucket["completed"]) + 1
        elif status_val == "in_progress":
            bucket["in_progress"] = int(bucket["in_progress"]) + 1
        elif status_val == "needs_revision":
            bucket["needs_revision"] = int(bucket["needs_revision"]) + 1

    total_tasks = len(task_dtos)
    completed_tasks = sum(1 for t in task_dtos if t.status == "completed")
    overall_pct = round((completed_tasks / total_tasks) * 100.0, 1) if total_tasks > 0 else 0.0

    semesters = [
        SemesterSummaryRead(
            semester=sem,
            year=((sem - 1) // 2) + 1,
            total_tasks=int(s["total"]),
            completed_tasks=int(s["completed"]),
            in_progress_tasks=int(s["in_progress"]),
            needs_revision_tasks=int(s["needs_revision"]),
            completion_percent=(
                round((int(s["completed"]) / int(s["total"])) * 100.0, 1)
                if int(s["total"]) > 0
                else 0.0
            ),
            total_estimated_hours=int(s["est_hours"]),
            logged_hours=round(float(s["logged_hours"]), 1),
        )
        for sem, s in sem_stats.items()
    ]

    next_actions: list[RecommendedActionRead] = []
    for action in unlock_eval.next_actions:
        t_uuid = UUID(str(action.task_id))
        tdto = task_dto_by_id.get(t_uuid)
        if tdto is None or tdto.explanation is None:
            continue
        next_actions.append(
            RecommendedActionRead(
                task_id=tdto.id,
                title=tdto.title,
                semester=tdto.semester,
                category=tdto.category,
                difficulty=tdto.difficulty,
                estimated_hours=tdto.estimated_hours,
                priority_score=tdto.priority_score,
                is_mandatory=tdto.is_mandatory,
                is_unlocked=tdto.is_unlocked,
                status=tdto.status,
                explanation=tdto.explanation,
            )
        )

    roadmap_dto = RoadmapRead(
        id=roadmap.id,
        user_id=roadmap.user_id,
        career_id=roadmap.career_id,
        career_name=roadmap.career.name if roadmap.career else None,
        version=roadmap.version,
        status=roadmap.status,  # type: ignore[arg-type]
        generation_reason=roadmap.generation_reason,
        generated_at=roadmap.generated_at,
        overall_progress_percent=overall_pct,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        tasks=task_dtos,
        semesters=semesters,
    )
    return roadmap_dto, next_actions, unlocked_by_id


def _load_active_roadmap_orm(db: Session, user_id: UUID) -> Roadmap | None:
    stmt = (
        select(Roadmap)
        .where(Roadmap.user_id == user_id, Roadmap.status == "active")
        .options(
            selectinload(Roadmap.career)
            .selectinload(CareerPath.career_skills)
            .selectinload(CareerSkill.skill),
            selectinload(Roadmap.tasks).selectinload(RoadmapTask.primary_skill),
        )
        .order_by(Roadmap.version.desc())
        .limit(1)
    )
    return db.scalar(stmt)


def generate_roadmap(
    db: Session,
    user: User,
    generation_reason: str = "manual_regeneration",
) -> RoadmapRead:
    """Generate and persist a new versioned 8-semester roadmap using the deterministic engine."""
    profile, career = _load_profile_with_career(db, user.id)
    student_skills_map = _load_student_skills_map(db, user.id)
    skill_prereqs, skill_names = _load_skill_prereqs(db)

    templates = db.scalars(
        select(TaskTemplate)
        .where(TaskTemplate.is_active.is_(True))
        .options(selectinload(TaskTemplate.primary_skill))
    ).all()
    if not templates:
        raise NotFoundError("No active task templates are available to build a roadmap.")

    task_prereqs = db.scalars(select(TaskPrerequisite)).all()
    task_prereq_edges = [(tp.task_template_id, tp.prerequisite_template_id) for tp in task_prereqs]

    # Preserve completed template IDs from previous active roadmap if regenerating
    existing_active = _load_active_roadmap_orm(db, user.id)
    completed_template_ids: set[str | UUID] = set()
    if existing_active is not None:
        existing_task_ids = [t.id for t in existing_active.tasks]
        if existing_task_ids:
            completed_rows = db.scalars(
                select(StudentProgress).where(
                    StudentProgress.user_id == user.id,
                    StudentProgress.roadmap_task_id.in_(existing_task_ids),
                    StudentProgress.status == "completed",
                )
            ).all()
            completed_task_id_set = {p.roadmap_task_id for p in completed_rows}
            for t in existing_active.tasks:
                if t.id in completed_task_id_set and t.task_template_id is not None:
                    completed_template_ids.add(t.task_template_id)

    # Archive any currently active roadmaps
    active_roadmaps = db.scalars(
        select(Roadmap).where(Roadmap.user_id == user.id, Roadmap.status == "active")
    ).all()
    for rm in active_roadmaps:
        rm.status = "archived"

    max_version = db.scalar(
        select(func.coalesce(func.max(Roadmap.version), 0)).where(Roadmap.user_id == user.id)
    )
    next_version = int(max_version or 0) + 1

    settings = get_settings()
    weights = ScoringWeights(
        w1_career_relevance=settings.SCORE_WEIGHT_CAREER_RELEVANCE,
        w2_skill_gap=settings.SCORE_WEIGHT_SKILL_GAP,
        w3_prerequisite_importance=settings.SCORE_WEIGHT_PREREQ_IMPORTANCE,
        w4_academic_relevance=settings.SCORE_WEIGHT_ACADEMIC_RELEVANCE,
        w5_time_feasibility=settings.SCORE_WEIGHT_TIME_FEASIBILITY,
    )

    template_inputs = [
        TaskTemplateInput(
            id=tpl.id,
            slug=tpl.slug,
            title=tpl.title,
            description=tpl.description,
            primary_skill_id=tpl.primary_skill_id,
            primary_skill_name=tpl.primary_skill.name if tpl.primary_skill else "",
            category=tpl.category,
            difficulty=tpl.difficulty,
            recommended_semester_min=tpl.recommended_semester_min,
            recommended_semester_max=tpl.recommended_semester_max,
            estimated_hours=tpl.estimated_hours,
            is_active=tpl.is_active,
        )
        for tpl in templates
    ]
    career_skill_inputs = [
        SkillRequirementInput(
            skill_id=cs.skill_id,
            skill_slug=cs.skill.slug if cs.skill else "",
            skill_name=cs.skill.name if cs.skill else "Unknown",
            category=cs.skill.category if cs.skill else "programming",
            required_level=cs.required_level,
            priority_weight=float(cs.priority_weight),
            is_mandatory=cs.is_mandatory,
        )
        for cs in career.career_skills
    ]
    student_skill_inputs = [
        StudentSkillInput(
            skill_id=ss.skill_id,
            proficiency_level=(
                None if ss.assessment_status == "not_assessed" else ss.proficiency_level
            ),
            assessment_status=ss.assessment_status,  # type: ignore[arg-type]
        )
        for ss in student_skills_map.values()
    ]
    profile_input = StudentProfileInput(
        current_semester=profile.current_semester,
        academic_year=profile.academic_year,
        available_hours_per_week=profile.available_hours_per_week,
        programming_experience=profile.programming_experience,
        preferred_learning_style=profile.preferred_learning_style,
        target_career_name=career.name,
        target_career_slug=career.slug,
    )

    build_result = build_personalized_roadmap(
        template_inputs,
        task_prereq_edges,
        career_skill_inputs,
        student_skill_inputs,
        profile_input,
        skill_prerequisites=skill_prereqs,
        skill_names=skill_names,
        weights=weights,
        existing_completed_template_ids=completed_template_ids or None,
    )

    now = utc_now()
    roadmap = Roadmap(
        user_id=user.id,
        career_id=career.id,
        version=next_version,
        status="active",
        generation_reason=generation_reason[:120],
        generated_at=now,
    )
    db.add(roadmap)
    db.flush()

    task_by_template_id: dict[UUID, RoadmapTask] = {}
    for out in build_result.tasks:
        tpl_uuid = UUID(str(out.task_template_id))
        rt = RoadmapTask(
            roadmap_id=roadmap.id,
            task_template_id=tpl_uuid,
            primary_skill_id=UUID(str(out.primary_skill_id)),
            title=out.title,
            description=out.description,
            semester=out.semester,
            category=out.category,
            difficulty=out.difficulty,
            estimated_hours=out.estimated_hours,
            priority_score=Decimal(f"{out.priority_score:.3f}"),
            is_mandatory=out.is_mandatory,
            explanation_text=out.explanation_text,
            next_step_text=out.next_step_text,
            order_in_semester=out.order_in_semester,
        )
        db.add(rt)
        task_by_template_id[tpl_uuid] = rt

    db.flush()

    for out in build_result.tasks:
        tpl_uuid = UUID(str(out.task_template_id))
        rt = task_by_template_id[tpl_uuid]
        for ptpl_id in out.prerequisite_template_ids:
            ptpl_uuid = UUID(str(ptpl_id))
            prereq_rt = task_by_template_id.get(ptpl_uuid)
            if prereq_rt is not None and prereq_rt.id != rt.id:
                db.add(
                    RoadmapTaskDependency(
                        task_id=rt.id,
                        prerequisite_task_id=prereq_rt.id,
                    )
                )

        is_completed = tpl_uuid in completed_template_ids
        db.add(
            StudentProgress(
                user_id=user.id,
                roadmap_task_id=rt.id,
                status="completed" if is_completed else "not_started",
                logged_hours=Decimal("0.0"),
                completion_date=now if is_completed else None,
            )
        )

    db.add(
        RecommendationLog(
            user_id=user.id,
            roadmap_id=roadmap.id,
            trigger_event=_map_trigger_event(generation_reason),
            top_recommendations=[
                {
                    "task_template_id": str(rec.task_template_id),
                    "title": rec.title,
                    "semester": rec.semester,
                    "priority_score": rec.priority_score,
                    "why_recommended": rec.explanation_text,
                }
                for rec in build_result.top_recommendations
            ],
        )
    )

    db.commit()
    reloaded = _load_active_roadmap_orm(db, user.id)
    assert reloaded is not None
    roadmap_dto, _, _ = _hydrate_roadmap_bundle(db, reloaded, profile)
    return roadmap_dto


def get_current_roadmap(db: Session, user: User) -> RoadmapRead:
    """Return the active roadmap, auto-generating on first access if target career is set."""
    profile, _ = _load_profile_with_career(db, user.id)
    roadmap = _load_active_roadmap_orm(db, user.id)
    if roadmap is None:
        return generate_roadmap(db, user, generation_reason="initial_generation")
    roadmap_dto, _, _ = _hydrate_roadmap_bundle(db, roadmap, profile)
    return roadmap_dto


def get_current_roadmap_bundle(
    db: Session, user: User
) -> tuple[Roadmap, RoadmapRead, list[RecommendedActionRead], dict[UUID, bool]]:
    """Internal helper returning ORM Roadmap alongside hydrated DTOs."""
    profile, _ = _load_profile_with_career(db, user.id)
    roadmap = _load_active_roadmap_orm(db, user.id)
    if roadmap is None:
        generate_roadmap(db, user, generation_reason="initial_generation")
        roadmap = _load_active_roadmap_orm(db, user.id)
        assert roadmap is not None
    roadmap_dto, next_actions, unlocked_by_id = _hydrate_roadmap_bundle(db, roadmap, profile)
    return roadmap, roadmap_dto, next_actions, unlocked_by_id


def update_task_progress(
    db: Session,
    user: User,
    task_id: UUID,
    payload: TaskProgressUpdateRequest,
) -> TaskProgressUpdateResponse:
    """Update StudentProgress for a roadmap task without mutating verified skill mastery."""
    row = db.execute(
        select(RoadmapTask, Roadmap.status)
        .join(Roadmap, RoadmapTask.roadmap_id == Roadmap.id)
        .where(RoadmapTask.id == task_id, Roadmap.user_id == user.id)
    ).first()
    if row is None:
        raise NotFoundError("Roadmap task not found")
    task, roadmap_status = row
    if roadmap_status != "active":
        raise ConflictError("Cannot update progress on an archived roadmap")

    profile, _ = _load_profile_with_career(db, user.id)
    roadmap = _load_active_roadmap_orm(db, user.id)
    if roadmap is None or roadmap.id != task.roadmap_id:
        roadmap = db.scalar(
            select(Roadmap)
            .where(Roadmap.id == task.roadmap_id, Roadmap.user_id == user.id)
            .options(
                selectinload(Roadmap.career)
                .selectinload(CareerPath.career_skills)
                .selectinload(CareerSkill.skill),
                selectinload(Roadmap.tasks).selectinload(RoadmapTask.primary_skill),
            )
        )
        assert roadmap is not None

    _, _, unlocked_before = _hydrate_roadmap_bundle(db, roadmap, profile)

    prog = db.scalar(
        select(StudentProgress).where(
            StudentProgress.user_id == user.id,
            StudentProgress.roadmap_task_id == task.id,
        )
    )
    now = utc_now()
    if prog is None:
        prog = StudentProgress(
            user_id=user.id,
            roadmap_task_id=task.id,
            status=payload.status,
            logged_hours=(
                Decimal(f"{payload.logged_hours:.1f}")
                if payload.logged_hours is not None
                else Decimal("0.0")
            ),
            notes=payload.notes,
            completion_date=now if payload.status == "completed" else None,
        )
        db.add(prog)
    else:
        prog.status = payload.status
        if payload.logged_hours is not None:
            prog.logged_hours = Decimal(f"{payload.logged_hours:.1f}")
        if "notes" in payload.model_fields_set:
            prog.notes = payload.notes
        prog.completion_date = now if payload.status == "completed" else None

    db.flush()

    roadmap_after, next_actions, unlocked_after = _hydrate_roadmap_bundle(db, roadmap, profile)
    newly_unlocked = [
        tid
        for tid, is_unlk in unlocked_after.items()
        if is_unlk and not unlocked_before.get(tid, False)
    ]

    if payload.status == "completed":
        db.add(
            RecommendationLog(
                user_id=user.id,
                roadmap_id=roadmap.id,
                trigger_event="task_completed",
                top_recommendations=[
                    {
                        "task_id": str(act.task_id),
                        "title": act.title,
                        "semester": act.semester,
                        "priority_score": act.priority_score,
                        "why_recommended": act.explanation.why_recommended,
                    }
                    for act in next_actions
                ],
            )
        )

    db.commit()

    updated_task_dto = next(t for t in roadmap_after.tasks if t.id == task.id)
    return TaskProgressUpdateResponse(
        task=updated_task_dto,
        overall_progress_percent=roadmap_after.overall_progress_percent,
        unlocked_task_ids=newly_unlocked,
        next_actions=next_actions,
    )
