"""Student profile, career path, and skill catalog services."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import NotFoundError
from app.models.taxonomy import CareerPath, CareerSkill, Skill
from app.models.user import StudentProfile, User
from app.schemas.career import CareerPathRead, CareerRequiredSkillRead
from app.schemas.profile import StudentProfileRead, StudentProfileUpdate
from app.schemas.skill import SkillRead


def serialize_career(career: CareerPath) -> CareerPathRead:
    """Convert a CareerPath ORM object (with career_skills) into CareerPathRead."""
    ordered_skills = sorted(
        career.career_skills,
        key=lambda cs: (
            not cs.is_mandatory,
            -float(cs.priority_weight),
            cs.skill.name if cs.skill else "",
        ),
    )
    required_skills = [
        CareerRequiredSkillRead(
            skill_id=cs.skill_id,
            skill=SkillRead.model_validate(cs.skill) if cs.skill is not None else None,
            skill_name=cs.skill.name if cs.skill is not None else None,
            skill_slug=cs.skill.slug if cs.skill is not None else None,
            category=cs.skill.category if cs.skill is not None else None,
            required_level=cs.required_level,
            priority_weight=float(cs.priority_weight),
            is_mandatory=cs.is_mandatory,
        )
        for cs in ordered_skills
    ]
    return CareerPathRead(
        id=career.id,
        slug=career.slug,
        name=career.name,
        description=career.description,
        typical_roles=list(career.typical_roles or []),
        required_skills=required_skills,
    )


def serialize_profile(profile: StudentProfile) -> StudentProfileRead:
    """Convert a StudentProfile ORM object into StudentProfileRead."""
    target_career = (
        serialize_career(profile.target_career)
        if profile.target_career is not None
        else None
    )
    return StudentProfileRead(
        id=profile.id,
        user_id=profile.user_id,
        college=profile.college,
        degree=profile.degree,
        branch=profile.branch,
        academic_year=profile.academic_year,
        current_semester=profile.current_semester,
        target_career_id=profile.target_career_id,
        programming_experience=profile.programming_experience,  # type: ignore[arg-type]
        available_hours_per_week=profile.available_hours_per_week,
        preferred_learning_style=profile.preferred_learning_style,  # type: ignore[arg-type]
        career_objectives=profile.career_objectives,
        onboarding_completed=profile.onboarding_completed,
        target_career=target_career,
    )


def _load_profile_for_user(db: Session, user_id: UUID) -> StudentProfile | None:
    stmt = (
        select(StudentProfile)
        .where(StudentProfile.user_id == user_id)
        .options(
            selectinload(StudentProfile.target_career)
            .selectinload(CareerPath.career_skills)
            .selectinload(CareerSkill.skill)
        )
    )
    return db.scalar(stmt)


def get_my_profile(db: Session, user: User) -> StudentProfileRead:
    """Fetch the authenticated user's student profile."""
    profile = _load_profile_for_user(db, user.id)
    if profile is None:
        raise NotFoundError("Student profile not found")
    return serialize_profile(profile)


def update_my_profile(
    db: Session,
    user: User,
    payload: StudentProfileUpdate,
) -> StudentProfileRead:
    """Update (or initialize) the authenticated user's student profile."""
    profile = db.scalar(select(StudentProfile).where(StudentProfile.user_id == user.id))
    if profile is None:
        profile = StudentProfile(user_id=user.id)
        db.add(profile)
        db.flush()

    updates = payload.model_dump(exclude_unset=True)

    if "target_career_id" in updates and updates["target_career_id"] is not None:
        career = db.scalar(
            select(CareerPath).where(
                CareerPath.id == updates["target_career_id"],
                CareerPath.is_active.is_(True),
            )
        )
        if career is None:
            raise NotFoundError("Selected career path was not found")

    for field, value in updates.items():
        if field in {"college", "branch", "career_objectives"}:
            setattr(profile, field, "" if value is None else value.strip())
        elif field == "degree":
            cleaned_degree = value.strip() if isinstance(value, str) else ""
            setattr(profile, field, cleaned_degree or "B.Tech")
        else:
            setattr(profile, field, value)

    db.commit()
    loaded = _load_profile_for_user(db, user.id)
    assert loaded is not None
    return serialize_profile(loaded)


def list_careers(db: Session) -> list[CareerPathRead]:
    """List all active career paths with their required skills."""
    stmt = (
        select(CareerPath)
        .where(CareerPath.is_active.is_(True))
        .options(
            selectinload(CareerPath.career_skills).selectinload(CareerSkill.skill)
        )
        .order_by(CareerPath.name.asc())
    )
    careers = db.scalars(stmt).all()
    return [serialize_career(c) for c in careers]


def get_career(db: Session, slug_or_id: str) -> CareerPathRead:
    """Fetch a single active career path by UUID or slug."""
    base_stmt = (
        select(CareerPath)
        .where(CareerPath.is_active.is_(True))
        .options(
            selectinload(CareerPath.career_skills).selectinload(CareerSkill.skill)
        )
    )
    career: CareerPath | None = None
    try:
        career_uuid = UUID(slug_or_id)
    except ValueError:
        career = db.scalar(base_stmt.where(CareerPath.slug == slug_or_id))
    else:
        career = db.scalar(base_stmt.where(CareerPath.id == career_uuid))

    if career is None:
        raise NotFoundError("Career path not found")
    return serialize_career(career)


def list_skills(db: Session) -> list[SkillRead]:
    """List all taxonomy skills ordered by category and name."""
    skills = db.scalars(select(Skill).order_by(Skill.category.asc(), Skill.name.asc())).all()
    return [SkillRead.model_validate(s) for s in skills]
