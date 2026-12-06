"""Admin Console services for AI provider configuration, metrics, users, and catalog CRUD."""

from uuid import UUID

import httpx
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.core.config import get_settings
from app.core.exceptions import ConflictError, NotFoundError
from app.core.security import hash_password
from app.models.base import utc_now
from app.models.career_prep import CompanyProfile
from app.models.mentor import AiProviderConfig
from app.models.resources import LearningResource, Project, ProjectSkill
from app.models.roadmap import Roadmap, RoadmapTask, StudentProgress
from app.models.taxonomy import CareerPath, CareerSkill, Skill
from app.models.user import StudentProfile, User
from app.schemas.admin import (
    AdminCareerCreate,
    AdminCareerUpdate,
    AdminCompanyCreate,
    AdminCompanyRead,
    AdminCompanyUpdate,
    AdminDeleteResponse,
    AdminMetricsResponse,
    AdminProjectCreate,
    AdminProjectRead,
    AdminProjectUpdate,
    AdminResourceCreate,
    AdminResourceRead,
    AdminResourceUpdate,
    AdminUserListResponse,
    AdminUserRead,
    AdminUserUpdate,
    AiHealthResponse,
    AiProviderConfigRead,
    AiProviderConfigUpdate,
)
from app.schemas.career import CareerPathRead
from app.services.mentor_service import _get_or_create_ai_config
from app.services.profile_service import serialize_career


def get_ai_config(db: Session) -> AiProviderConfigRead:
    return AiProviderConfigRead.model_validate(_get_or_create_ai_config(db))


def update_ai_config(
    db: Session,
    admin_user: User,
    payload: AiProviderConfigUpdate,
) -> AiProviderConfigRead:
    config = _get_or_create_ai_config(db)
    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(config, field, value)
    config.updated_by = admin_user.id
    config.updated_at = utc_now()
    db.commit()
    db.refresh(config)
    return AiProviderConfigRead.model_validate(config)


async def check_ai_health(db: Session) -> AiHealthResponse:
    settings = get_settings()
    config = get_ai_config(db)
    base_url = settings.LITELLM_URL.strip().rstrip("/")
    if not base_url:
        return AiHealthResponse(
            litellm_reachable=False,
            routing_mode=config.routing_mode,
            ai_enabled=config.ai_enabled,
            primary_model=config.primary_model,
            litellm_url=base_url,
            detail="LITELLM_URL is not configured",
            config=config,
        )

    headers = {}
    if settings.LITELLM_MASTER_KEY.strip():
        headers["Authorization"] = f"Bearer {settings.LITELLM_MASTER_KEY.strip()}"

    reachable = False
    detail = "Unreachable"
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(3.0)) as client:
            res = await client.get(f"{base_url}/health/liveliness", headers=headers)
            if res.status_code == 404:
                res = await client.get(f"{base_url}/v1/models", headers=headers)
            if res.status_code < 400:
                reachable = True
                detail = f"LiteLLM responded {res.status_code}"
            else:
                detail = f"LiteLLM returned HTTP {res.status_code}"
    except httpx.HTTPError as exc:
        detail = f"LiteLLM unreachable: {type(exc).__name__}"

    return AiHealthResponse(
        litellm_reachable=reachable,
        routing_mode=config.routing_mode,
        ai_enabled=config.ai_enabled,
        primary_model=config.primary_model,
        litellm_url=base_url,
        detail=detail,
        config=config,
    )


def get_metrics(db: Session) -> AdminMetricsResponse:
    return AdminMetricsResponse(
        users_count=int(db.scalar(select(func.count(User.id))) or 0),
        profiles_count=int(db.scalar(select(func.count(StudentProfile.id))) or 0),
        roadmaps_count=int(db.scalar(select(func.count(Roadmap.id))) or 0),
        completed_tasks_count=int(
            db.scalar(
                select(func.count(StudentProgress.id)).where(
                    StudentProgress.status == "completed"
                )
            )
            or 0
        ),
        roadmap_tasks_count=int(db.scalar(select(func.count(RoadmapTask.id))) or 0),
        resources_count=int(db.scalar(select(func.count(LearningResource.id))) or 0),
        projects_count=int(db.scalar(select(func.count(Project.id))) or 0),
        companies_count=int(db.scalar(select(func.count(CompanyProfile.id))) or 0),
        careers_count=int(db.scalar(select(func.count(CareerPath.id))) or 0),
        skills_count=int(db.scalar(select(func.count(Skill.id))) or 0),
    )


def list_users(db: Session) -> AdminUserListResponse:
    users = db.scalars(select(User).order_by(User.created_at.desc())).all()
    return AdminUserListResponse(
        items=[AdminUserRead.model_validate(u) for u in users]
    )


def update_user(
    db: Session,
    user_id: UUID,
    payload: AdminUserUpdate,
) -> AdminUserRead:
    user = db.get(User, user_id)
    if user is None:
        raise NotFoundError("User not found")

    updates = payload.model_dump(exclude_unset=True)
    if "is_active" in updates and updates["is_active"] is not None:
        user.is_active = updates["is_active"]
    if "role" in updates and updates["role"] is not None:
        user.role = updates["role"]
    if "reset_password" in updates and updates["reset_password"]:
        user.password_hash = hash_password(updates["reset_password"])

    db.commit()
    db.refresh(user)
    return AdminUserRead.model_validate(user)


# --- Learning Resources CRUD ---


def create_resource(db: Session, payload: AdminResourceCreate) -> AdminResourceRead:
    if db.get(Skill, payload.skill_id) is None:
        raise NotFoundError("Skill not found")
    resource = LearningResource(
        skill_id=payload.skill_id,
        title=payload.title.strip(),
        resource_type=payload.resource_type,
        url=payload.url.strip(),
        provider_name=payload.provider_name.strip(),
        difficulty_level=payload.difficulty_level,
        is_free=payload.is_free,
        is_active=payload.is_active,
        last_checked_at=utc_now(),
    )
    db.add(resource)
    db.commit()
    db.refresh(resource)
    return AdminResourceRead.model_validate(resource)


def update_resource(
    db: Session,
    resource_id: UUID,
    payload: AdminResourceUpdate,
) -> AdminResourceRead:
    resource = db.get(LearningResource, resource_id)
    if resource is None:
        raise NotFoundError("Learning resource not found")
    updates = payload.model_dump(exclude_unset=True)
    if "skill_id" in updates and updates["skill_id"] is not None:
        if db.get(Skill, updates["skill_id"]) is None:
            raise NotFoundError("Skill not found")
    for field, value in updates.items():
        if value is not None:
            setattr(resource, field, value.strip() if isinstance(value, str) else value)
    resource.last_checked_at = utc_now()
    db.commit()
    db.refresh(resource)
    return AdminResourceRead.model_validate(resource)


def delete_resource(db: Session, resource_id: UUID) -> AdminDeleteResponse:
    resource = db.get(LearningResource, resource_id)
    if resource is None:
        raise NotFoundError("Learning resource not found")
    db.delete(resource)
    db.commit()
    return AdminDeleteResponse(deleted=True, id=resource_id)


# --- Projects CRUD ---


def _serialize_project(project: Project) -> AdminProjectRead:
    return AdminProjectRead(
        id=project.id,
        title=project.title,
        description=project.description,
        difficulty=project.difficulty,
        category=project.category,
        technology_stack=list(project.technology_stack or []),
        expected_outcome=project.expected_outcome,
        learning_objectives=list(project.learning_objectives or []),
        career_id=project.career_id,
        skill_ids=[ps.skill_id for ps in project.project_skills],
    )


def create_project(db: Session, payload: AdminProjectCreate) -> AdminProjectRead:
    if payload.career_id is not None and db.get(CareerPath, payload.career_id) is None:
        raise NotFoundError("Career path not found")

    project = Project(
        title=payload.title.strip(),
        description=payload.description,
        difficulty=payload.difficulty,
        category=payload.category,
        technology_stack=payload.technology_stack,
        expected_outcome=payload.expected_outcome,
        learning_objectives=payload.learning_objectives,
        career_id=payload.career_id,
    )
    db.add(project)
    db.flush()

    for sid in dict.fromkeys(payload.skill_ids):
        if db.get(Skill, sid) is None:
            raise NotFoundError(f"Skill {sid} not found")
        db.add(ProjectSkill(project_id=project.id, skill_id=sid))

    db.commit()
    loaded = db.scalar(
        select(Project)
        .where(Project.id == project.id)
        .options(selectinload(Project.project_skills))
    )
    assert loaded is not None
    return _serialize_project(loaded)


def update_project(
    db: Session,
    project_id: UUID,
    payload: AdminProjectUpdate,
) -> AdminProjectRead:
    project = db.scalar(
        select(Project)
        .where(Project.id == project_id)
        .options(selectinload(Project.project_skills))
    )
    if project is None:
        raise NotFoundError("Project not found")

    updates = payload.model_dump(exclude_unset=True)
    if "career_id" in updates and updates["career_id"] is not None:
        if db.get(CareerPath, updates["career_id"]) is None:
            raise NotFoundError("Career path not found")

    skill_ids = updates.pop("skill_ids", None)
    for field, value in updates.items():
        if value is not None or field == "career_id":
            setattr(project, field, value.strip() if isinstance(value, str) else value)

    if skill_ids is not None:
        project.project_skills.clear()
        db.flush()
        for sid in dict.fromkeys(skill_ids):
            if db.get(Skill, sid) is None:
                raise NotFoundError(f"Skill {sid} not found")
            project.project_skills.append(ProjectSkill(project_id=project.id, skill_id=sid))

    db.commit()
    db.expire(project, ["project_skills"])
    loaded = db.scalar(
        select(Project)
        .where(Project.id == project.id)
        .options(selectinload(Project.project_skills))
    )
    assert loaded is not None
    return _serialize_project(loaded)


def delete_project(db: Session, project_id: UUID) -> AdminDeleteResponse:
    project = db.get(Project, project_id)
    if project is None:
        raise NotFoundError("Project not found")
    db.delete(project)
    db.commit()
    return AdminDeleteResponse(deleted=True, id=project_id)


# --- Companies CRUD ---


def create_company(db: Session, payload: AdminCompanyCreate) -> AdminCompanyRead:
    slug = payload.slug.strip().lower()
    if db.scalar(select(CompanyProfile).where(CompanyProfile.slug == slug)) is not None:
        raise ConflictError("A company profile with this slug already exists")

    company = CompanyProfile(
        slug=slug,
        name=payload.name.strip(),
        role_focus=payload.role_focus.strip(),
        eligibility_summary=payload.eligibility_summary,
        hiring_stages_json=payload.hiring_stages_json,
        frequent_topics=payload.frequent_topics,
        source_attribution=payload.source_attribution,
        data_confidence=payload.data_confidence,
        last_verified_at=utc_now(),
    )
    db.add(company)
    db.commit()
    db.refresh(company)
    return AdminCompanyRead.model_validate(company)


def update_company(
    db: Session,
    company_id: UUID,
    payload: AdminCompanyUpdate,
) -> AdminCompanyRead:
    company = db.get(CompanyProfile, company_id)
    if company is None:
        raise NotFoundError("Company profile not found")

    updates = payload.model_dump(exclude_unset=True)
    if "slug" in updates and updates["slug"] is not None:
        new_slug = updates["slug"].strip().lower()
        existing = db.scalar(
            select(CompanyProfile).where(
                CompanyProfile.slug == new_slug,
                CompanyProfile.id != company_id,
            )
        )
        if existing is not None:
            raise ConflictError("A company profile with this slug already exists")
        updates["slug"] = new_slug

    for field, value in updates.items():
        if value is not None:
            setattr(company, field, value.strip() if isinstance(value, str) else value)
    company.last_verified_at = utc_now()
    db.commit()
    db.refresh(company)
    return AdminCompanyRead.model_validate(company)


def delete_company(db: Session, company_id: UUID) -> AdminDeleteResponse:
    company = db.get(CompanyProfile, company_id)
    if company is None:
        raise NotFoundError("Company profile not found")
    db.delete(company)
    db.commit()
    return AdminDeleteResponse(deleted=True, id=company_id)


# --- Careers CRUD ---


def create_career(db: Session, payload: AdminCareerCreate) -> CareerPathRead:
    slug = payload.slug.strip().lower()
    if db.scalar(select(CareerPath).where(CareerPath.slug == slug)) is not None:
        raise ConflictError("A career path with this slug already exists")
    career = CareerPath(
        slug=slug,
        name=payload.name.strip(),
        description=payload.description,
        typical_roles=payload.typical_roles,
        is_active=payload.is_active,
    )
    db.add(career)
    db.commit()
    loaded = db.scalar(
        select(CareerPath)
        .where(CareerPath.id == career.id)
        .options(selectinload(CareerPath.career_skills).selectinload(CareerSkill.skill))
    )
    assert loaded is not None
    return serialize_career(loaded)


def update_career(
    db: Session,
    career_id: UUID,
    payload: AdminCareerUpdate,
) -> CareerPathRead:
    career = db.scalar(
        select(CareerPath)
        .where(CareerPath.id == career_id)
        .options(selectinload(CareerPath.career_skills).selectinload(CareerSkill.skill))
    )
    if career is None:
        raise NotFoundError("Career path not found")

    updates = payload.model_dump(exclude_unset=True)
    if "slug" in updates and updates["slug"] is not None:
        new_slug = updates["slug"].strip().lower()
        existing = db.scalar(
            select(CareerPath).where(
                CareerPath.slug == new_slug,
                CareerPath.id != career_id,
            )
        )
        if existing is not None:
            raise ConflictError("A career path with this slug already exists")
        updates["slug"] = new_slug

    for field, value in updates.items():
        if value is not None:
            setattr(career, field, value.strip() if isinstance(value, str) else value)
    db.commit()
    loaded = db.scalar(
        select(CareerPath)
        .where(CareerPath.id == career.id)
        .options(selectinload(CareerPath.career_skills).selectinload(CareerSkill.skill))
    )
    assert loaded is not None
    return serialize_career(loaded)


def delete_career(db: Session, career_id: UUID) -> AdminDeleteResponse:
    career = db.get(CareerPath, career_id)
    if career is None:
        raise NotFoundError("Career path not found")

    has_roadmap = db.scalar(select(Roadmap.id).where(Roadmap.career_id == career_id).limit(1))
    has_profile = db.scalar(
        select(StudentProfile.id).where(StudentProfile.target_career_id == career_id).limit(1)
    )
    if has_roadmap is not None or has_profile is not None:
        raise ConflictError(
            "Cannot delete career path while student profiles or roadmaps reference it; deactivate it instead."
        )

    db.delete(career)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError(
            "Cannot delete career path while other records reference it; deactivate it instead."
        ) from exc
    return AdminDeleteResponse(deleted=True, id=career_id)
