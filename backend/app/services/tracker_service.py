"""Phase 4 career preparation services: resources, projects, DSA, opportunities, and placements."""

from dataclasses import dataclass
import math
from typing import Any
from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import NotFoundError
from app.models.assessment import StudentSkill
from app.models.base import utc_now
from app.models.career_prep import (
    CompanyProfile,
    DsaProblem,
    DsaTopic,
    Opportunity,
    StudentCompanyPrep,
    StudentDsaProgress,
    StudentOpportunityProgress,
)
from app.models.resources import LearningResource, Project, ProjectSkill
from app.models.resources import StudentProject
from app.models.taxonomy import CareerPath, CareerSkill, Skill
from app.models.user import StudentProfile, User
from app.schemas.career_prep import (
    CompanyPrepUpdateRequest,
    CompanyProfileRead,
    DsaProblemRead,
    DsaProblemStatusUpdateRequest,
    DsaTopicRead,
    HiringStageItem,
    LearningResourceRead,
    OpportunityChecklistItem,
    OpportunityProgressUpdateRequest,
    OpportunityRead,
    OpportunitySkillStatus,
    ProjectRead,
    ProjectSkillItem,
    ProjectStatusUpdateRequest,
)

_SKILL_MET_THRESHOLD = 50

_DIFFICULTY_ORDER_BY_EXPERIENCE: dict[str, dict[str, int]] = {
    "none": {"beginner": 0, "intermediate": 1, "advanced": 2},
    "beginner": {"beginner": 0, "intermediate": 1, "advanced": 2},
    "intermediate": {"intermediate": 0, "beginner": 1, "advanced": 2},
    "advanced": {"advanced": 0, "intermediate": 1, "beginner": 2},
}

_DSA_DIFFICULTY_ORDER: dict[str, int] = {
    "easy": 0,
    "medium": 1,
    "hard": 2,
}


@dataclass(slots=True)
class _StudentContext:
    programming_experience: str
    is_beginner: bool
    current_semester: int
    target_career_id: UUID | None
    career_skill_req: dict[UUID, int]
    skill_levels: dict[UUID, int]


def _load_student_context(db: Session, user: User) -> _StudentContext:
    profile = db.scalar(
        select(StudentProfile)
        .where(StudentProfile.user_id == user.id)
        .options(selectinload(StudentProfile.target_career).selectinload(CareerPath.career_skills))
    )
    experience = profile.programming_experience if profile is not None else "beginner"
    is_beginner = experience in ("none", "beginner")
    current_semester = profile.current_semester if profile is not None else 1
    target_career_id = profile.target_career_id if profile is not None else None

    career_skill_req: dict[UUID, int] = {}
    if profile is not None and profile.target_career is not None:
        for cs in profile.target_career.career_skills:
            career_skill_req[cs.skill_id] = cs.required_level

    skill_rows = db.scalars(select(StudentSkill).where(StudentSkill.user_id == user.id)).all()
    skill_levels: dict[UUID, int] = {
        row.skill_id: row.proficiency_level
        for row in skill_rows
        if row.assessment_status != "not_assessed"
    }

    return _StudentContext(
        programming_experience=experience,
        is_beginner=is_beginner,
        current_semester=current_semester,
        target_career_id=target_career_id,
        career_skill_req=career_skill_req,
        skill_levels=skill_levels,
    )


def _merge_checklist_state(
    existing_state: Any,
    incoming_state: dict[str, bool],
) -> dict[str, bool]:
    if len(incoming_state) == 0:
        return {}
    merged = dict(existing_state) if isinstance(existing_state, dict) else {}
    for key, val in incoming_state.items():
        merged[str(key)] = bool(val)
    return merged


def _parse_checklist_items(raw: Any) -> list[OpportunityChecklistItem]:
    if not isinstance(raw, list):
        return []
    items: list[OpportunityChecklistItem] = []
    for entry in raw:
        if isinstance(entry, dict) and "id" in entry and "label" in entry:
            items.append(
                OpportunityChecklistItem(
                    id=str(entry["id"]),
                    label=str(entry["label"]),
                )
            )
    return items


def _parse_hiring_stages(raw: Any) -> list[HiringStageItem]:
    if not isinstance(raw, list):
        return []
    stages: list[HiringStageItem] = []
    for idx, entry in enumerate(raw, start=1):
        if isinstance(entry, dict):
            stages.append(
                HiringStageItem(
                    stage=int(entry.get("stage", idx)),
                    name=str(entry.get("name", f"Stage {idx}")),
                    details=str(entry.get("details", "")),
                )
            )
    stages.sort(key=lambda s: s.stage)
    return stages


# ---------------------------------------------------------------------------
# 1. Learning Resources
# ---------------------------------------------------------------------------


def list_resources(
    db: Session,
    user: User,
    *,
    skill_id: UUID | None = None,
    difficulty: str | None = None,
    resource_type: str | None = None,
    q: str | None = None,
) -> list[LearningResourceRead]:
    """List active learning resources with personalized recommendation and ordering."""
    ctx = _load_student_context(db, user)

    stmt = (
        select(LearningResource)
        .join(Skill, LearningResource.skill_id == Skill.id)
        .where(LearningResource.is_active.is_(True))
        .options(selectinload(LearningResource.skill))
    )
    if skill_id is not None:
        stmt = stmt.where(LearningResource.skill_id == skill_id)
    if difficulty is not None:
        stmt = stmt.where(LearningResource.difficulty_level == difficulty)
    if resource_type is not None:
        stmt = stmt.where(LearningResource.resource_type == resource_type)
    if q is not None and q.strip():
        needle = q.strip().lower()
        stmt = stmt.where(
            or_(
                func.lower(LearningResource.title).contains(needle, autoescape=True),
                func.lower(LearningResource.provider_name).contains(needle, autoescape=True),
                func.lower(Skill.name).contains(needle, autoescape=True),
                func.lower(Skill.slug).contains(needle, autoescape=True),
            )
        )

    resources = db.scalars(stmt).all()

    career_skill_ids = set(ctx.career_skill_req.keys())
    gap_skill_ids = {
        sid
        for sid, req_level in ctx.career_skill_req.items()
        if ctx.skill_levels.get(sid) is None or ctx.skill_levels[sid] < req_level
    }

    diff_ranks = _DIFFICULTY_ORDER_BY_EXPERIENCE.get(
        ctx.programming_experience, _DIFFICULTY_ORDER_BY_EXPERIENCE["beginner"]
    )

    def _is_recommended(res: LearningResource) -> bool:
        current_lvl = ctx.skill_levels.get(res.skill_id)
        if ctx.is_beginner:
            level_ok = res.difficulty_level == "beginner" or (
                current_lvl is not None and current_lvl >= 60 and res.difficulty_level == "intermediate"
            )
        elif ctx.programming_experience == "intermediate":
            level_ok = res.difficulty_level in ("beginner", "intermediate") or (
                current_lvl is not None and current_lvl >= 75
            )
        else:
            level_ok = True

        if not level_ok:
            return False

        if career_skill_ids:
            target_skills = gap_skill_ids if gap_skill_ids else career_skill_ids
            return res.skill_id in target_skills

        return current_lvl is None or current_lvl < 60

    enriched: list[tuple[tuple[Any, ...], LearningResourceRead]] = []
    for res in resources:
        skill = res.skill
        recommended = _is_recommended(res)
        dto = LearningResourceRead(
            id=res.id,
            skill_id=res.skill_id,
            skill_name=skill.name if skill is not None else "",
            skill_slug=skill.slug if skill is not None else "",
            skill_category=skill.category if skill is not None else "",
            title=res.title,
            resource_type=res.resource_type,  # type: ignore[arg-type]
            url=res.url,
            provider_name=res.provider_name,
            difficulty_level=res.difficulty_level,  # type: ignore[arg-type]
            is_free=res.is_free,
            is_active=res.is_active,
            last_checked_at=res.last_checked_at,
            recommended_for_student=recommended,
        )

        diff_rank = diff_ranks.get(res.difficulty_level, 9)
        if ctx.is_beginner:
            # Ensure beginner-appropriate resources always precede intermediate/advanced.
            sort_key: tuple[Any, ...] = (
                diff_rank,
                not recommended,
                res.skill_id not in gap_skill_ids,
                res.skill_id not in career_skill_ids,
                dto.skill_name.lower(),
                dto.title.lower(),
            )
        else:
            sort_key = (
                not recommended,
                diff_rank,
                res.skill_id not in gap_skill_ids,
                dto.skill_name.lower(),
                dto.title.lower(),
            )
        enriched.append((sort_key, dto))

    enriched.sort(key=lambda item: item[0])
    return [dto for _, dto in enriched]


# ---------------------------------------------------------------------------
# 2. Portfolio Projects
# ---------------------------------------------------------------------------


def _serialize_project(
    project: Project,
    sp: StudentProject | None,
    ctx: _StudentContext,
) -> ProjectRead:
    req_skills: list[ProjectSkillItem] = []
    missing_names: list[str] = []
    ordered_ps = sorted(
        project.project_skills,
        key=lambda ps: ps.skill.name.lower() if ps.skill is not None else "",
    )
    for ps in ordered_ps:
        if ps.skill is None:
            continue
        lvl = ctx.skill_levels.get(ps.skill_id)
        is_met = lvl is not None and lvl >= _SKILL_MET_THRESHOLD
        if not is_met:
            missing_names.append(ps.skill.name)
        req_skills.append(
            ProjectSkillItem(
                skill_id=ps.skill_id,
                skill_slug=ps.skill.slug,
                skill_name=ps.skill.name,
                is_met=is_met,
                current_level=lvl,
            )
        )

    all_skills_met = len(missing_names) == 0
    career_match = ctx.target_career_id is not None and project.career_id == ctx.target_career_id
    level_match = (not ctx.is_beginner) or project.difficulty in ("beginner", "intermediate")
    recommended = (career_match or ctx.target_career_id is None) and level_match

    return ProjectRead(
        id=project.id,
        title=project.title,
        description=project.description,
        difficulty=project.difficulty,  # type: ignore[arg-type]
        category=project.category,
        technology_stack=list(project.technology_stack or []),
        expected_outcome=project.expected_outcome,
        learning_objectives=list(project.learning_objectives or []),
        career_id=project.career_id,
        career_slug=project.career.slug if project.career is not None else None,
        career_name=project.career.name if project.career is not None else None,
        required_skills=req_skills,
        missing_skill_names=missing_names,
        all_skills_met=all_skills_met,
        recommended_for_student=recommended,
        status=(sp.status if sp is not None else None),  # type: ignore[arg-type]
        repo_url=sp.repo_url if sp is not None else None,
        notes=sp.notes if sp is not None else None,
        updated_at=sp.updated_at if sp is not None else None,
    )


def list_projects(
    db: Session,
    user: User,
    *,
    difficulty: str | None = None,
    career_id: UUID | None = None,
    status: str | None = None,
) -> list[ProjectRead]:
    """List portfolio projects with student skill readiness and saved tracker status."""
    ctx = _load_student_context(db, user)

    stmt = select(Project).options(
        selectinload(Project.career),
        selectinload(Project.project_skills).selectinload(ProjectSkill.skill),
    )
    if difficulty is not None:
        stmt = stmt.where(Project.difficulty == difficulty)
    if career_id is not None:
        stmt = stmt.where(Project.career_id == career_id)

    projects = db.scalars(stmt).all()
    student_projects = {
        sp.project_id: sp
        for sp in db.scalars(
            select(StudentProject).where(StudentProject.user_id == user.id)
        ).all()
    }

    diff_ranks = _DIFFICULTY_ORDER_BY_EXPERIENCE.get(
        ctx.programming_experience, _DIFFICULTY_ORDER_BY_EXPERIENCE["beginner"]
    )

    ranked: list[tuple[tuple[Any, ...], ProjectRead]] = []
    for project in projects:
        sp = student_projects.get(project.id)
        current_status = sp.status if sp is not None else None
        if status is not None and current_status != status:
            continue

        dto = _serialize_project(project, sp, ctx)
        career_match = (
            ctx.target_career_id is not None and project.career_id == ctx.target_career_id
        )
        sort_key: tuple[Any, ...] = (
            not career_match if ctx.target_career_id is not None else False,
            diff_ranks.get(project.difficulty, 9),
            not dto.all_skills_met,
            project.title.lower(),
        )
        ranked.append((sort_key, dto))

    ranked.sort(key=lambda item: item[0])
    return [dto for _, dto in ranked]


def update_project_status(
    db: Session,
    user: User,
    project_id: UUID,
    payload: ProjectStatusUpdateRequest,
) -> ProjectRead:
    """Create or update a student's progress on a portfolio project."""
    project = db.scalar(
        select(Project)
        .where(Project.id == project_id)
        .options(
            selectinload(Project.career),
            selectinload(Project.project_skills).selectinload(ProjectSkill.skill),
        )
    )
    if project is None:
        raise NotFoundError("Project not found")

    sp = db.scalar(
        select(StudentProject).where(
            StudentProject.user_id == user.id,
            StudentProject.project_id == project.id,
        )
    )
    now = utc_now()
    if sp is None:
        sp = StudentProject(
            user_id=user.id,
            project_id=project.id,
            status=payload.status,
            repo_url=payload.repo_url,
            notes=payload.notes,
            updated_at=now,
        )
        db.add(sp)
    else:
        sp.status = payload.status
        if "repo_url" in payload.model_fields_set:
            sp.repo_url = payload.repo_url
        if "notes" in payload.model_fields_set:
            sp.notes = payload.notes
        sp.updated_at = now

    db.commit()
    db.refresh(sp)
    ctx = _load_student_context(db, user)
    return _serialize_project(project, sp, ctx)


# ---------------------------------------------------------------------------
# 3. DSA Topics & Problem Tracker
# ---------------------------------------------------------------------------


def list_dsa_topics(db: Session, user: User) -> list[DsaTopicRead]:
    """Return ordered DSA topics with prerequisite status, counts, and per-problem status."""
    topics = db.scalars(
        select(DsaTopic)
        .options(selectinload(DsaTopic.problems))
        .order_by(DsaTopic.order_index.asc(), DsaTopic.name.asc())
    ).all()

    progress_by_problem = {
        row.problem_id: row
        for row in db.scalars(
            select(StudentDsaProgress).where(StudentDsaProgress.user_id == user.id)
        ).all()
    }

    topic_by_id = {topic.id: topic for topic in topics}
    topic_counts: dict[UUID, tuple[int, int, int]] = {}

    for topic in topics:
        total = len(topic.problems)
        solved = 0
        revisit = 0
        for problem in topic.problems:
            prog = progress_by_problem.get(problem.id)
            if prog is not None:
                if prog.status == "solved":
                    solved += 1
                elif prog.status == "revisit":
                    revisit += 1
        topic_counts[topic.id] = (solved, revisit, total)

    result: list[DsaTopicRead] = []
    for topic in topics:
        solved_count, revisit_count, total_count = topic_counts[topic.id]
        prereq_topic = (
            topic_by_id.get(topic.prerequisite_topic_id)
            if topic.prerequisite_topic_id is not None
            else None
        )
        if prereq_topic is None:
            prereq_met = True
        else:
            prereq_solved, _prereq_revisit, prereq_total = topic_counts[prereq_topic.id]
            if prereq_total == 0:
                prereq_met = True
            else:
                required_solved = math.ceil(prereq_total * 0.5)
                prereq_met = prereq_solved >= required_solved

        ordered_problems = sorted(
            topic.problems,
            key=lambda p: (
                _DSA_DIFFICULTY_ORDER.get(p.difficulty, 9),
                not p.is_core_sheet,
                p.title.lower(),
            ),
        )
        problem_dtos = []
        for problem in ordered_problems:
            prog = progress_by_problem.get(problem.id)
            problem_dtos.append(
                DsaProblemRead(
                    id=problem.id,
                    topic_id=problem.topic_id,
                    title=problem.title,
                    difficulty=problem.difficulty,  # type: ignore[arg-type]
                    platform_name=problem.platform_name,
                    external_url=problem.external_url,
                    is_core_sheet=problem.is_core_sheet,
                    status=(prog.status if prog is not None else "todo"),  # type: ignore[arg-type]
                    solved_at=prog.solved_at if prog is not None else None,
                    notes=prog.notes if prog is not None else None,
                )
            )

        result.append(
            DsaTopicRead(
                id=topic.id,
                slug=topic.slug,
                name=topic.name,
                order_index=topic.order_index,
                prerequisite_topic_id=topic.prerequisite_topic_id,
                prerequisite_topic_slug=prereq_topic.slug if prereq_topic is not None else None,
                prerequisite_topic_name=prereq_topic.name if prereq_topic is not None else None,
                prerequisite_met=prereq_met,
                practice_guide_url=topic.practice_guide_url,
                solved_count=solved_count,
                revisit_count=revisit_count,
                total_count=total_count,
                problems=problem_dtos,
            )
        )

    return result


def update_dsa_problem_status(
    db: Session,
    user: User,
    problem_id: UUID,
    payload: DsaProblemStatusUpdateRequest,
) -> DsaProblemRead:
    """Create or update a student's status on a DSA problem and return updated topic counts."""
    problem = db.get(DsaProblem, problem_id)
    if problem is None:
        raise NotFoundError("DSA problem not found")

    progress = db.scalar(
        select(StudentDsaProgress).where(
            StudentDsaProgress.user_id == user.id,
            StudentDsaProgress.problem_id == problem.id,
        )
    )
    now = utc_now()
    if progress is None:
        progress = StudentDsaProgress(
            user_id=user.id,
            problem_id=problem.id,
            status=payload.status,
            solved_at=now if payload.status == "solved" else None,
            notes=payload.notes,
        )
        db.add(progress)
    else:
        progress.status = payload.status
        if payload.status == "solved":
            progress.solved_at = now
        elif payload.status == "todo":
            progress.solved_at = None
        if "notes" in payload.model_fields_set:
            progress.notes = payload.notes

    db.commit()
    db.refresh(progress)

    topic_problem_ids = db.scalars(
        select(DsaProblem.id).where(DsaProblem.topic_id == problem.topic_id)
    ).all()
    topic_total_count = len(topic_problem_ids)
    topic_solved_count = 0
    if topic_problem_ids:
        topic_solved_count = db.scalar(
            select(func.count(StudentDsaProgress.id)).where(
                StudentDsaProgress.user_id == user.id,
                StudentDsaProgress.problem_id.in_(topic_problem_ids),
                StudentDsaProgress.status == "solved",
            )
        ) or 0

    return DsaProblemRead(
        id=problem.id,
        topic_id=problem.topic_id,
        title=problem.title,
        difficulty=problem.difficulty,  # type: ignore[arg-type]
        platform_name=problem.platform_name,
        external_url=problem.external_url,
        is_core_sheet=problem.is_core_sheet,
        status=progress.status,  # type: ignore[arg-type]
        solved_at=progress.solved_at,
        notes=progress.notes,
        topic_solved_count=int(topic_solved_count),
        topic_total_count=topic_total_count,
    )


# ---------------------------------------------------------------------------
# 4. Opportunities (Internships, Hackathons, External Listings)
# ---------------------------------------------------------------------------


def _serialize_opportunity(
    opp: Opportunity,
    prog: StudentOpportunityProgress | None,
    skills_by_id: dict[UUID, Skill],
    ctx: _StudentContext,
) -> OpportunityRead:
    req_skills: list[OpportunitySkillStatus] = []
    req_skill_names: list[str] = []
    for raw_id in opp.required_skill_ids or []:
        try:
            sid = UUID(str(raw_id))
        except ValueError:
            continue
        skill = skills_by_id.get(sid)
        if skill is None:
            continue
        lvl = ctx.skill_levels.get(sid)
        req_skill_names.append(skill.name)
        req_skills.append(
            OpportunitySkillStatus(
                skill_id=sid,
                skill_slug=skill.slug,
                skill_name=skill.name,
                is_met=(lvl is not None and lvl >= _SKILL_MET_THRESHOLD),
                current_level=lvl,
            )
        )

    checklist_state = (
        {str(k): bool(v) for k, v in prog.checklist_state.items()}
        if prog is not None and isinstance(prog.checklist_state, dict)
        else {}
    )

    return OpportunityRead(
        id=opp.id,
        opportunity_type=opp.opportunity_type,  # type: ignore[arg-type]
        title=opp.title,
        description=opp.description,
        target_semester_min=opp.target_semester_min,
        required_skill_ids=list(opp.required_skill_ids or []),
        required_skill_names=req_skill_names,
        required_skills=req_skills,
        checklist_json=_parse_checklist_items(opp.checklist_json),
        external_url=opp.external_url,
        is_external=opp.is_external,
        last_verified_at=opp.last_verified_at,
        meets_semester_target=ctx.current_semester >= opp.target_semester_min,
        status=(prog.status if prog is not None else None),  # type: ignore[arg-type]
        checklist_state=checklist_state,
        updated_at=prog.updated_at if prog is not None else None,
    )


def _load_skills_by_ids(db: Session, raw_ids: list[str]) -> dict[UUID, Skill]:
    referenced_skill_ids: set[UUID] = set()
    for raw_id in raw_ids:
        try:
            referenced_skill_ids.add(UUID(str(raw_id)))
        except ValueError:
            continue
    if not referenced_skill_ids:
        return {}
    return {
        skill.id: skill
        for skill in db.scalars(select(Skill).where(Skill.id.in_(referenced_skill_ids))).all()
    }


def list_opportunities(
    db: Session,
    user: User,
    *,
    opportunity_type: str | None = None,
) -> list[OpportunityRead]:
    """List internship/hackathon prep guides and external listings with checklist progress."""
    ctx = _load_student_context(db, user)

    stmt = select(Opportunity)
    if opportunity_type is not None:
        stmt = stmt.where(Opportunity.opportunity_type == opportunity_type)
    stmt = stmt.order_by(
        Opportunity.target_semester_min.asc(),
        Opportunity.opportunity_type.asc(),
        Opportunity.title.asc(),
    )

    opportunities = db.scalars(stmt).all()
    progress_by_opp = {
        row.opportunity_id: row
        for row in db.scalars(
            select(StudentOpportunityProgress).where(
                StudentOpportunityProgress.user_id == user.id
            )
        ).all()
    }

    all_raw_skill_ids = [
        raw_id for opp in opportunities for raw_id in (opp.required_skill_ids or [])
    ]
    skills_by_id = _load_skills_by_ids(db, all_raw_skill_ids)

    return [
        _serialize_opportunity(opp, progress_by_opp.get(opp.id), skills_by_id, ctx)
        for opp in opportunities
    ]


def update_opportunity_progress(
    db: Session,
    user: User,
    opportunity_id: UUID,
    payload: OpportunityProgressUpdateRequest,
) -> OpportunityRead:
    """Create or update a student's preparation status and checklist for an opportunity."""
    opp = db.get(Opportunity, opportunity_id)
    if opp is None:
        raise NotFoundError("Opportunity not found")

    prog = db.scalar(
        select(StudentOpportunityProgress).where(
            StudentOpportunityProgress.user_id == user.id,
            StudentOpportunityProgress.opportunity_id == opp.id,
        )
    )
    now = utc_now()
    if prog is None:
        prog = StudentOpportunityProgress(
            user_id=user.id,
            opportunity_id=opp.id,
            status=payload.status or "saved",
            checklist_state=(
                {str(k): bool(v) for k, v in payload.checklist_state.items()}
                if payload.checklist_state is not None
                else {}
            ),
            updated_at=now,
        )
        db.add(prog)
    else:
        if payload.status is not None:
            prog.status = payload.status
        if "checklist_state" in payload.model_fields_set and payload.checklist_state is not None:
            prog.checklist_state = _merge_checklist_state(
                prog.checklist_state, payload.checklist_state
            )
        prog.updated_at = now

    db.commit()
    db.refresh(prog)
    ctx = _load_student_context(db, user)
    skills_by_id = _load_skills_by_ids(db, list(opp.required_skill_ids or []))
    return _serialize_opportunity(opp, prog, skills_by_id, ctx)


# ---------------------------------------------------------------------------
# 5. Placements & Company Profiles
# ---------------------------------------------------------------------------


def _serialize_company_profile(
    company: CompanyProfile,
    prep: StudentCompanyPrep | None,
) -> CompanyProfileRead:
    checklist_state = (
        {str(k): bool(v) for k, v in prep.checklist_state.items()}
        if prep is not None and isinstance(prep.checklist_state, dict)
        else {}
    )
    return CompanyProfileRead(
        id=company.id,
        slug=company.slug,
        name=company.name,
        role_focus=company.role_focus,
        eligibility_summary=company.eligibility_summary,
        hiring_stages_json=_parse_hiring_stages(company.hiring_stages_json),
        frequent_topics=list(company.frequent_topics or []),
        source_attribution=company.source_attribution,
        data_confidence=company.data_confidence,  # type: ignore[arg-type]
        last_verified_at=company.last_verified_at,
        readiness_status=(prep.readiness_status if prep is not None else "exploring"),  # type: ignore[arg-type]
        checklist_state=checklist_state,
        updated_at=prep.updated_at if prep is not None else None,
    )


def list_company_profiles(
    db: Session,
    user: User,
    *,
    q: str | None = None,
) -> list[CompanyProfileRead]:
    """List company placement profiles with attribution/confidence metadata and student prep."""
    stmt = select(CompanyProfile).order_by(CompanyProfile.name.asc())
    if q is not None and q.strip():
        needle = q.strip().lower()
        stmt = stmt.where(
            or_(
                func.lower(CompanyProfile.name).contains(needle, autoescape=True),
                func.lower(CompanyProfile.role_focus).contains(needle, autoescape=True),
                func.lower(CompanyProfile.slug).contains(needle, autoescape=True),
            )
        )

    companies = db.scalars(stmt).all()
    prep_by_company = {
        row.company_id: row
        for row in db.scalars(
            select(StudentCompanyPrep).where(StudentCompanyPrep.user_id == user.id)
        ).all()
    }

    return [
        _serialize_company_profile(company, prep_by_company.get(company.id))
        for company in companies
    ]


def update_company_prep(
    db: Session,
    user: User,
    company_id: UUID,
    payload: CompanyPrepUpdateRequest,
) -> CompanyProfileRead:
    """Create or update a student's placement readiness status and prep checklist for a company."""
    company = db.get(CompanyProfile, company_id)
    if company is None:
        raise NotFoundError("Company profile not found")

    prep = db.scalar(
        select(StudentCompanyPrep).where(
            StudentCompanyPrep.user_id == user.id,
            StudentCompanyPrep.company_id == company.id,
        )
    )
    now = utc_now()
    if prep is None:
        prep = StudentCompanyPrep(
            user_id=user.id,
            company_id=company.id,
            readiness_status=payload.readiness_status or "exploring",
            checklist_state=(
                {str(k): bool(v) for k, v in payload.checklist_state.items()}
                if payload.checklist_state is not None
                else {}
            ),
            updated_at=now,
        )
        db.add(prep)
    else:
        if payload.readiness_status is not None:
            prep.readiness_status = payload.readiness_status
        if "checklist_state" in payload.model_fields_set and payload.checklist_state is not None:
            prep.checklist_state = _merge_checklist_state(
                prep.checklist_state, payload.checklist_state
            )
        prep.updated_at = now

    db.commit()
    db.refresh(prep)
    return _serialize_company_profile(company, prep)
