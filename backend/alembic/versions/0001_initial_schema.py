"""Initial PathPilot normalized PostgreSQL schema.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-05 00:00:00.000000
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0001_initial_schema"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

JSONB_TYPE = sa.JSON().with_variant(postgresql.JSONB(), "postgresql")
TEXT_ARRAY_TYPE = postgresql.ARRAY(sa.Text()).with_variant(sa.JSON(), "sqlite")


def upgrade() -> None:
    # 1. users
    op.create_table(
        "users",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.Text(), nullable=False),
        sa.Column("role", sa.String(length=20), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("role IN ('student', 'admin')", name="ck_users_role"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    # 2. career_paths
    op.create_table(
        "career_paths",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("slug", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("typical_roles", TEXT_ARRAY_TYPE, nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug"),
    )

    # 3. skills
    op.create_table(
        "skills",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("slug", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("category", sa.String(length=30), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.CheckConstraint(
            "category IN ('programming', 'dsa', 'core_cs', 'web_dev', "
            "'data_ml', 'cloud_devops', 'security', 'career_soft')",
            name="ck_skills_category",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug"),
    )

    # 4. dsa_topics
    op.create_table(
        "dsa_topics",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("slug", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("order_index", sa.SmallInteger(), nullable=False),
        sa.Column("prerequisite_topic_id", sa.Uuid(), nullable=True),
        sa.Column("practice_guide_url", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(
            ["prerequisite_topic_id"], ["dsa_topics.id"], ondelete="SET NULL"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug"),
    )

    # 5. assessments
    op.create_table(
        "assessments",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("slug", sa.String(length=64), nullable=False),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("assessment_type", sa.String(length=30), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.CheckConstraint(
            "assessment_type IN ('onboarding_diagnostic', 'skill_verification')",
            name="ck_assessments_type",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug"),
    )

    # 6. opportunities
    op.create_table(
        "opportunities",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("opportunity_type", sa.String(length=30), nullable=False),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("target_semester_min", sa.SmallInteger(), nullable=False),
        sa.Column("required_skill_ids", TEXT_ARRAY_TYPE, nullable=False),
        sa.Column("checklist_json", JSONB_TYPE, nullable=False),
        sa.Column("external_url", sa.Text(), nullable=True),
        sa.Column("is_external", sa.Boolean(), nullable=False),
        sa.Column("last_verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "opportunity_type IN ('internship_guide', 'hackathon_guide', 'external_listing')",
            name="ck_opportunities_type",
        ),
        sa.CheckConstraint("target_semester_min BETWEEN 1 AND 8", name="ck_opportunities_sem_min"),
        sa.PrimaryKeyConstraint("id"),
    )

    # 7. company_profiles
    op.create_table(
        "company_profiles",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("slug", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("role_focus", sa.String(length=120), nullable=False),
        sa.Column("eligibility_summary", sa.Text(), nullable=False),
        sa.Column("hiring_stages_json", JSONB_TYPE, nullable=False),
        sa.Column("frequent_topics", TEXT_ARRAY_TYPE, nullable=False),
        sa.Column("source_attribution", sa.String(length=200), nullable=False),
        sa.Column("data_confidence", sa.String(length=40), nullable=False),
        sa.Column("last_verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "data_confidence IN ('sourced', 'approximate_subject_to_change')",
            name="ck_company_profiles_confidence",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug"),
    )

    # 8. ai_provider_configs
    op.create_table(
        "ai_provider_configs",
        sa.Column("id", sa.SmallInteger(), nullable=False),
        sa.Column("ai_enabled", sa.Boolean(), nullable=False),
        sa.Column("routing_mode", sa.String(length=30), nullable=False),
        sa.Column("primary_model", sa.String(length=100), nullable=False),
        sa.Column("fallback_models", TEXT_ARRAY_TYPE, nullable=False),
        sa.Column("max_context_turns", sa.SmallInteger(), nullable=False),
        sa.Column("updated_by", sa.Uuid(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("id = 1", name="ck_ai_provider_configs_singleton"),
        sa.CheckConstraint(
            "routing_mode IN ('cloud_auto', 'local_ollama', 'deterministic_only')",
            name="ck_ai_provider_configs_routing",
        ),
        sa.CheckConstraint(
            "max_context_turns BETWEEN 1 AND 20", name="ck_ai_provider_configs_turns"
        ),
        sa.ForeignKeyConstraint(["updated_by"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )

    # 9. password_reset_tokens
    op.create_table(
        "password_reset_tokens",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("token_hash", sa.String(length=128), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("used_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("token_hash"),
    )
    op.create_index(
        "ix_password_reset_tokens_user_id", "password_reset_tokens", ["user_id"], unique=False
    )

    # 10. student_profiles
    op.create_table(
        "student_profiles",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("college", sa.String(length=200), nullable=False),
        sa.Column("degree", sa.String(length=80), nullable=False),
        sa.Column("branch", sa.String(length=100), nullable=False),
        sa.Column("academic_year", sa.SmallInteger(), nullable=False),
        sa.Column("current_semester", sa.SmallInteger(), nullable=False),
        sa.Column("target_career_id", sa.Uuid(), nullable=True),
        sa.Column("programming_experience", sa.String(length=20), nullable=False),
        sa.Column("available_hours_per_week", sa.SmallInteger(), nullable=False),
        sa.Column("preferred_learning_style", sa.String(length=20), nullable=False),
        sa.Column("career_objectives", sa.Text(), nullable=False),
        sa.Column("onboarding_completed", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("academic_year BETWEEN 1 AND 4", name="ck_student_profiles_year"),
        sa.CheckConstraint("current_semester BETWEEN 1 AND 8", name="ck_student_profiles_sem"),
        sa.CheckConstraint(
            "programming_experience IN ('none', 'beginner', 'intermediate', 'advanced')",
            name="ck_student_profiles_exp",
        ),
        sa.CheckConstraint(
            "available_hours_per_week BETWEEN 1 AND 80", name="ck_student_profiles_hrs"
        ),
        sa.CheckConstraint(
            "preferred_learning_style IN ('visual', 'reading', 'hands_on', 'mixed')",
            name="ck_student_profiles_style",
        ),
        sa.ForeignKeyConstraint(["target_career_id"], ["career_paths.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id"),
    )

    # 11. skill_aliases
    op.create_table(
        "skill_aliases",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("skill_id", sa.Uuid(), nullable=False),
        sa.Column("alias", sa.String(length=120), nullable=False),
        sa.ForeignKeyConstraint(["skill_id"], ["skills.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("alias"),
    )
    op.create_index("ix_skill_aliases_skill_id", "skill_aliases", ["skill_id"], unique=False)

    # 12. career_skills
    op.create_table(
        "career_skills",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("career_id", sa.Uuid(), nullable=False),
        sa.Column("skill_id", sa.Uuid(), nullable=False),
        sa.Column("required_level", sa.SmallInteger(), nullable=False),
        sa.Column("priority_weight", sa.Numeric(precision=4, scale=3), nullable=False),
        sa.Column("is_mandatory", sa.Boolean(), nullable=False),
        sa.CheckConstraint("required_level BETWEEN 1 AND 100", name="ck_career_skills_req_level"),
        sa.CheckConstraint(
            "priority_weight >= 0 AND priority_weight <= 1", name="ck_career_skills_weight"
        ),
        sa.ForeignKeyConstraint(["career_id"], ["career_paths.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["skill_id"], ["skills.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("career_id", "skill_id", name="uq_career_skills_career_skill"),
    )
    op.create_index("ix_career_skills_career_id", "career_skills", ["career_id"], unique=False)
    op.create_index("ix_career_skills_skill_id", "career_skills", ["skill_id"], unique=False)

    # 13. skill_prerequisites
    op.create_table(
        "skill_prerequisites",
        sa.Column("skill_id", sa.Uuid(), nullable=False),
        sa.Column("prerequisite_skill_id", sa.Uuid(), nullable=False),
        sa.CheckConstraint("skill_id <> prerequisite_skill_id", name="ck_skill_prereq_not_self"),
        sa.ForeignKeyConstraint(["prerequisite_skill_id"], ["skills.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["skill_id"], ["skills.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("skill_id", "prerequisite_skill_id"),
    )

    # 14. student_skills
    op.create_table(
        "student_skills",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("skill_id", sa.Uuid(), nullable=False),
        sa.Column("proficiency_level", sa.SmallInteger(), nullable=False),
        sa.Column("assessment_status", sa.String(length=20), nullable=False),
        sa.Column("last_verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("proficiency_level BETWEEN 0 AND 100", name="ck_student_skills_prof"),
        sa.CheckConstraint(
            "assessment_status IN ('not_assessed', 'self_reported', 'verified_quiz')",
            name="ck_student_skills_status",
        ),
        sa.ForeignKeyConstraint(["skill_id"], ["skills.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "skill_id", name="uq_student_skills_user_skill"),
    )
    op.create_index("ix_student_skills_user_id", "student_skills", ["user_id"], unique=False)
    op.create_index("ix_student_skills_skill_id", "student_skills", ["skill_id"], unique=False)

    # 15. assessment_questions
    op.create_table(
        "assessment_questions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("assessment_id", sa.Uuid(), nullable=False),
        sa.Column("skill_id", sa.Uuid(), nullable=False),
        sa.Column("question_type", sa.String(length=20), nullable=False),
        sa.Column("prompt", sa.Text(), nullable=False),
        sa.Column("options_json", JSONB_TYPE, nullable=False),
        sa.Column("correct_answer_json", JSONB_TYPE, nullable=False),
        sa.Column("difficulty", sa.String(length=20), nullable=False),
        sa.Column("weight", sa.Numeric(precision=4, scale=2), nullable=False),
        sa.Column("order_index", sa.SmallInteger(), nullable=False),
        sa.CheckConstraint(
            "question_type IN ('mcq', 'multi_select', 'self_rating')",
            name="ck_assessment_questions_type",
        ),
        sa.CheckConstraint(
            "difficulty IN ('beginner', 'intermediate', 'advanced')",
            name="ck_assessment_questions_diff",
        ),
        sa.ForeignKeyConstraint(["assessment_id"], ["assessments.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["skill_id"], ["skills.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_assessment_questions_assessment_id",
        "assessment_questions",
        ["assessment_id"],
        unique=False,
    )
    op.create_index(
        "ix_assessment_questions_skill_id", "assessment_questions", ["skill_id"], unique=False
    )

    # 16. assessment_attempts
    op.create_table(
        "assessment_attempts",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("assessment_id", sa.Uuid(), nullable=False),
        sa.Column("score_percent", sa.Numeric(precision=5, scale=2), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["assessment_id"], ["assessments.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_assessment_attempts_user_id", "assessment_attempts", ["user_id"], unique=False
    )
    op.create_index(
        "ix_assessment_attempts_assessment_id",
        "assessment_attempts",
        ["assessment_id"],
        unique=False,
    )

    # 17. assessment_responses
    op.create_table(
        "assessment_responses",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("attempt_id", sa.Uuid(), nullable=False),
        sa.Column("question_id", sa.Uuid(), nullable=False),
        sa.Column("response_json", JSONB_TYPE, nullable=False),
        sa.Column("earned_score", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.ForeignKeyConstraint(["attempt_id"], ["assessment_attempts.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["question_id"], ["assessment_questions.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "attempt_id", "question_id", name="uq_assessment_responses_attempt_question"
        ),
    )
    op.create_index(
        "ix_assessment_responses_attempt_id", "assessment_responses", ["attempt_id"], unique=False
    )

    # 18. task_templates
    op.create_table(
        "task_templates",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("slug", sa.String(length=80), nullable=False),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("primary_skill_id", sa.Uuid(), nullable=False),
        sa.Column("category", sa.String(length=30), nullable=False),
        sa.Column("difficulty", sa.String(length=20), nullable=False),
        sa.Column("recommended_semester_min", sa.SmallInteger(), nullable=False),
        sa.Column("recommended_semester_max", sa.SmallInteger(), nullable=False),
        sa.Column("estimated_hours", sa.SmallInteger(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.CheckConstraint(
            "category IN ('fundamentals', 'dsa', 'core_cs', 'development', "
            "'project', 'internship_prep', 'placement_prep')",
            name="ck_task_templates_category",
        ),
        sa.CheckConstraint(
            "difficulty IN ('beginner', 'intermediate', 'advanced')",
            name="ck_task_templates_difficulty",
        ),
        sa.CheckConstraint(
            "recommended_semester_min BETWEEN 1 AND 8", name="ck_task_templates_sem_min"
        ),
        sa.CheckConstraint(
            "recommended_semester_max BETWEEN 1 AND 8", name="ck_task_templates_sem_max"
        ),
        sa.CheckConstraint(
            "recommended_semester_min <= recommended_semester_max",
            name="ck_task_templates_sem_range",
        ),
        sa.ForeignKeyConstraint(["primary_skill_id"], ["skills.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug"),
    )
    op.create_index(
        "ix_task_templates_primary_skill_id", "task_templates", ["primary_skill_id"], unique=False
    )

    # 19. task_prerequisites
    op.create_table(
        "task_prerequisites",
        sa.Column("task_template_id", sa.Uuid(), nullable=False),
        sa.Column("prerequisite_template_id", sa.Uuid(), nullable=False),
        sa.CheckConstraint(
            "task_template_id <> prerequisite_template_id", name="ck_task_prereq_not_self"
        ),
        sa.ForeignKeyConstraint(
            ["prerequisite_template_id"], ["task_templates.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["task_template_id"], ["task_templates.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("task_template_id", "prerequisite_template_id"),
    )

    # 20. roadmaps
    op.create_table(
        "roadmaps",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("career_id", sa.Uuid(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("generation_reason", sa.String(length=120), nullable=False),
        sa.Column("generated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("status IN ('active', 'archived')", name="ck_roadmaps_status"),
        sa.ForeignKeyConstraint(["career_id"], ["career_paths.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "version", name="uq_roadmaps_user_version"),
    )
    op.create_index("ix_roadmaps_user_id", "roadmaps", ["user_id"], unique=False)
    op.create_index("ix_roadmaps_career_id", "roadmaps", ["career_id"], unique=False)

    # 21. roadmap_tasks
    op.create_table(
        "roadmap_tasks",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("roadmap_id", sa.Uuid(), nullable=False),
        sa.Column("task_template_id", sa.Uuid(), nullable=True),
        sa.Column("primary_skill_id", sa.Uuid(), nullable=True),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("semester", sa.SmallInteger(), nullable=False),
        sa.Column("category", sa.String(length=40), nullable=False),
        sa.Column("difficulty", sa.String(length=20), nullable=False),
        sa.Column("estimated_hours", sa.SmallInteger(), nullable=False),
        sa.Column("priority_score", sa.Numeric(precision=5, scale=3), nullable=False),
        sa.Column("is_mandatory", sa.Boolean(), nullable=False),
        sa.Column("explanation_text", sa.Text(), nullable=False),
        sa.Column("next_step_text", sa.Text(), nullable=False),
        sa.Column("order_in_semester", sa.SmallInteger(), nullable=False),
        sa.CheckConstraint("semester BETWEEN 1 AND 8", name="ck_roadmap_tasks_semester"),
        sa.ForeignKeyConstraint(["primary_skill_id"], ["skills.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["roadmap_id"], ["roadmaps.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["task_template_id"], ["task_templates.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_roadmap_tasks_roadmap_id", "roadmap_tasks", ["roadmap_id"], unique=False)
    op.create_index(
        "ix_roadmap_tasks_roadmap_semester",
        "roadmap_tasks",
        ["roadmap_id", "semester"],
        unique=False,
    )

    # 22. roadmap_task_dependencies
    op.create_table(
        "roadmap_task_dependencies",
        sa.Column("task_id", sa.Uuid(), nullable=False),
        sa.Column("prerequisite_task_id", sa.Uuid(), nullable=False),
        sa.CheckConstraint("task_id <> prerequisite_task_id", name="ck_roadmap_task_dep_not_self"),
        sa.ForeignKeyConstraint(["prerequisite_task_id"], ["roadmap_tasks.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["task_id"], ["roadmap_tasks.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("task_id", "prerequisite_task_id"),
    )

    # 23. student_progress
    op.create_table(
        "student_progress",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("roadmap_task_id", sa.Uuid(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("logged_hours", sa.Numeric(precision=5, scale=1), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("completion_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "status IN ('not_started', 'in_progress', 'completed', 'needs_revision')",
            name="ck_student_progress_status",
        ),
        sa.ForeignKeyConstraint(["roadmap_task_id"], ["roadmap_tasks.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "roadmap_task_id", name="uq_student_progress_user_task"),
    )
    op.create_index("ix_student_progress_user_id", "student_progress", ["user_id"], unique=False)
    op.create_index(
        "ix_student_progress_roadmap_task_id",
        "student_progress",
        ["roadmap_task_id"],
        unique=False,
    )
    op.create_index(
        "ix_student_progress_user_status", "student_progress", ["user_id", "status"], unique=False
    )

    # 24. weekly_plans
    op.create_table(
        "weekly_plans",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("roadmap_id", sa.Uuid(), nullable=False),
        sa.Column("week_start_date", sa.Date(), nullable=False),
        sa.Column("budget_hours", sa.SmallInteger(), nullable=False),
        sa.Column("planned_hours", sa.Numeric(precision=5, scale=1), nullable=False),
        sa.Column("is_overloaded", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["roadmap_id"], ["roadmaps.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "week_start_date", name="uq_weekly_plans_user_week"),
    )
    op.create_index("ix_weekly_plans_user_id", "weekly_plans", ["user_id"], unique=False)

    # 25. weekly_plan_items
    op.create_table(
        "weekly_plan_items",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("weekly_plan_id", sa.Uuid(), nullable=False),
        sa.Column("roadmap_task_id", sa.Uuid(), nullable=False),
        sa.Column("allocated_hours", sa.Numeric(precision=4, scale=1), nullable=False),
        sa.Column("day_slot", sa.String(length=12), nullable=False),
        sa.Column("is_done", sa.Boolean(), nullable=False),
        sa.Column("order_index", sa.SmallInteger(), nullable=False),
        sa.CheckConstraint(
            "day_slot IN ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun', 'flexible')",
            name="ck_weekly_plan_items_day_slot",
        ),
        sa.ForeignKeyConstraint(["roadmap_task_id"], ["roadmap_tasks.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["weekly_plan_id"], ["weekly_plans.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_weekly_plan_items_weekly_plan_id",
        "weekly_plan_items",
        ["weekly_plan_id"],
        unique=False,
    )

    # 26. learning_resources
    op.create_table(
        "learning_resources",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("skill_id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("resource_type", sa.String(length=20), nullable=False),
        sa.Column("url", sa.Text(), nullable=False),
        sa.Column("provider_name", sa.String(length=80), nullable=False),
        sa.Column("difficulty_level", sa.String(length=20), nullable=False),
        sa.Column("is_free", sa.Boolean(), nullable=False),
        sa.Column("last_checked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.CheckConstraint(
            "resource_type IN ('documentation', 'course', 'video', 'article', 'practice', 'book')",
            name="ck_learning_resources_type",
        ),
        sa.CheckConstraint(
            "difficulty_level IN ('beginner', 'intermediate', 'advanced')",
            name="ck_learning_resources_diff",
        ),
        sa.ForeignKeyConstraint(["skill_id"], ["skills.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_learning_resources_skill_id", "learning_resources", ["skill_id"], unique=False
    )

    # 27. projects
    op.create_table(
        "projects",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("difficulty", sa.String(length=20), nullable=False),
        sa.Column("category", sa.String(length=60), nullable=False),
        sa.Column("technology_stack", TEXT_ARRAY_TYPE, nullable=False),
        sa.Column("expected_outcome", sa.Text(), nullable=False),
        sa.Column("learning_objectives", TEXT_ARRAY_TYPE, nullable=False),
        sa.Column("career_id", sa.Uuid(), nullable=True),
        sa.CheckConstraint(
            "difficulty IN ('beginner', 'intermediate', 'advanced')",
            name="ck_projects_difficulty",
        ),
        sa.ForeignKeyConstraint(["career_id"], ["career_paths.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )

    # 28. project_skills
    op.create_table(
        "project_skills",
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("skill_id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["skill_id"], ["skills.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("project_id", "skill_id"),
    )

    # 29. student_projects
    op.create_table(
        "student_projects",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("repo_url", sa.Text(), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "status IN ('planned', 'in_progress', 'completed')",
            name="ck_student_projects_status",
        ),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "project_id", name="uq_student_projects_user_project"),
    )
    op.create_index("ix_student_projects_user_id", "student_projects", ["user_id"], unique=False)

    # 30. dsa_problems
    op.create_table(
        "dsa_problems",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("topic_id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column("difficulty", sa.String(length=16), nullable=False),
        sa.Column("platform_name", sa.String(length=60), nullable=False),
        sa.Column("external_url", sa.Text(), nullable=False),
        sa.Column("is_core_sheet", sa.Boolean(), nullable=False),
        sa.CheckConstraint("difficulty IN ('easy', 'medium', 'hard')", name="ck_dsa_problems_diff"),
        sa.ForeignKeyConstraint(["topic_id"], ["dsa_topics.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_dsa_problems_topic_id", "dsa_problems", ["topic_id"], unique=False)

    # 31. student_dsa_progress
    op.create_table(
        "student_dsa_progress",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("problem_id", sa.Uuid(), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("solved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.CheckConstraint("status IN ('todo', 'solved', 'revisit')", name="ck_student_dsa_status"),
        sa.ForeignKeyConstraint(["problem_id"], ["dsa_problems.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "problem_id", name="uq_student_dsa_user_problem"),
    )
    op.create_index(
        "ix_student_dsa_progress_user_id", "student_dsa_progress", ["user_id"], unique=False
    )

    # 32. student_opportunity_progress
    op.create_table(
        "student_opportunity_progress",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("opportunity_id", sa.Uuid(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("checklist_state", JSONB_TYPE, nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "status IN ('saved', 'preparing', 'applied', 'completed')",
            name="ck_student_opportunity_status",
        ),
        sa.ForeignKeyConstraint(["opportunity_id"], ["opportunities.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "opportunity_id", name="uq_student_opportunity_user_opp"),
    )
    op.create_index(
        "ix_student_opportunity_progress_user_id",
        "student_opportunity_progress",
        ["user_id"],
        unique=False,
    )

    # 33. student_company_prep
    op.create_table(
        "student_company_prep",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("company_id", sa.Uuid(), nullable=False),
        sa.Column("readiness_status", sa.String(length=20), nullable=False),
        sa.Column("checklist_state", JSONB_TYPE, nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "readiness_status IN ('exploring', 'preparing', 'ready')",
            name="ck_student_company_readiness",
        ),
        sa.ForeignKeyConstraint(["company_id"], ["company_profiles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "company_id", name="uq_student_company_user_company"),
    )
    op.create_index(
        "ix_student_company_prep_user_id", "student_company_prep", ["user_id"], unique=False
    )

    # 34. ai_chat_sessions
    op.create_table(
        "ai_chat_sessions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_ai_chat_sessions_user_id", "ai_chat_sessions", ["user_id"], unique=False)

    # 35. ai_chat_messages
    op.create_table(
        "ai_chat_messages",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("session_id", sa.Uuid(), nullable=False),
        sa.Column("sender", sa.String(length=20), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("provider_used", sa.String(length=80), nullable=False),
        sa.Column("mode", sa.String(length=30), nullable=False),
        sa.Column("grounded_refs", JSONB_TYPE, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("sender IN ('user', 'assistant')", name="ck_ai_chat_messages_sender"),
        sa.CheckConstraint(
            "mode IN ('llm', 'deterministic_fallback')", name="ck_ai_chat_messages_mode"
        ),
        sa.ForeignKeyConstraint(["session_id"], ["ai_chat_sessions.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_ai_chat_messages_session_id", "ai_chat_messages", ["session_id"], unique=False
    )

    # 36. recommendation_logs
    op.create_table(
        "recommendation_logs",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("roadmap_id", sa.Uuid(), nullable=False),
        sa.Column("trigger_event", sa.String(length=40), nullable=False),
        sa.Column("top_recommendations", JSONB_TYPE, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "trigger_event IN ('onboarding', 'goal_change', 'task_completed', 'assessment_submitted')",
            name="ck_recommendation_logs_trigger",
        ),
        sa.ForeignKeyConstraint(["roadmap_id"], ["roadmaps.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_recommendation_logs_user_id", "recommendation_logs", ["user_id"], unique=False
    )
    op.create_index(
        "ix_recommendation_logs_roadmap_id", "recommendation_logs", ["roadmap_id"], unique=False
    )


def downgrade() -> None:
    op.drop_index("ix_recommendation_logs_roadmap_id", table_name="recommendation_logs")
    op.drop_index("ix_recommendation_logs_user_id", table_name="recommendation_logs")
    op.drop_table("recommendation_logs")

    op.drop_index("ix_ai_chat_messages_session_id", table_name="ai_chat_messages")
    op.drop_table("ai_chat_messages")

    op.drop_index("ix_ai_chat_sessions_user_id", table_name="ai_chat_sessions")
    op.drop_table("ai_chat_sessions")

    op.drop_index("ix_student_company_prep_user_id", table_name="student_company_prep")
    op.drop_table("student_company_prep")

    op.drop_index(
        "ix_student_opportunity_progress_user_id", table_name="student_opportunity_progress"
    )
    op.drop_table("student_opportunity_progress")

    op.drop_index("ix_student_dsa_progress_user_id", table_name="student_dsa_progress")
    op.drop_table("student_dsa_progress")

    op.drop_index("ix_dsa_problems_topic_id", table_name="dsa_problems")
    op.drop_table("dsa_problems")

    op.drop_index("ix_student_projects_user_id", table_name="student_projects")
    op.drop_table("student_projects")

    op.drop_table("project_skills")
    op.drop_table("projects")

    op.drop_index("ix_learning_resources_skill_id", table_name="learning_resources")
    op.drop_table("learning_resources")

    op.drop_index("ix_weekly_plan_items_weekly_plan_id", table_name="weekly_plan_items")
    op.drop_table("weekly_plan_items")

    op.drop_index("ix_weekly_plans_user_id", table_name="weekly_plans")
    op.drop_table("weekly_plans")

    op.drop_index("ix_student_progress_user_status", table_name="student_progress")
    op.drop_index("ix_student_progress_roadmap_task_id", table_name="student_progress")
    op.drop_index("ix_student_progress_user_id", table_name="student_progress")
    op.drop_table("student_progress")

    op.drop_table("roadmap_task_dependencies")

    op.drop_index("ix_roadmap_tasks_roadmap_semester", table_name="roadmap_tasks")
    op.drop_index("ix_roadmap_tasks_roadmap_id", table_name="roadmap_tasks")
    op.drop_table("roadmap_tasks")

    op.drop_index("ix_roadmaps_career_id", table_name="roadmaps")
    op.drop_index("ix_roadmaps_user_id", table_name="roadmaps")
    op.drop_table("roadmaps")

    op.drop_table("task_prerequisites")

    op.drop_index("ix_task_templates_primary_skill_id", table_name="task_templates")
    op.drop_table("task_templates")

    op.drop_index("ix_assessment_responses_attempt_id", table_name="assessment_responses")
    op.drop_table("assessment_responses")

    op.drop_index("ix_assessment_attempts_assessment_id", table_name="assessment_attempts")
    op.drop_index("ix_assessment_attempts_user_id", table_name="assessment_attempts")
    op.drop_table("assessment_attempts")

    op.drop_index("ix_assessment_questions_skill_id", table_name="assessment_questions")
    op.drop_index("ix_assessment_questions_assessment_id", table_name="assessment_questions")
    op.drop_table("assessment_questions")

    op.drop_index("ix_student_skills_skill_id", table_name="student_skills")
    op.drop_index("ix_student_skills_user_id", table_name="student_skills")
    op.drop_table("student_skills")

    op.drop_table("skill_prerequisites")

    op.drop_index("ix_career_skills_skill_id", table_name="career_skills")
    op.drop_index("ix_career_skills_career_id", table_name="career_skills")
    op.drop_table("career_skills")

    op.drop_index("ix_skill_aliases_skill_id", table_name="skill_aliases")
    op.drop_table("skill_aliases")

    op.drop_table("student_profiles")

    op.drop_index("ix_password_reset_tokens_user_id", table_name="password_reset_tokens")
    op.drop_table("password_reset_tokens")

    op.drop_table("ai_provider_configs")
    op.drop_table("company_profiles")
    op.drop_table("opportunities")
    op.drop_table("assessments")
    op.drop_table("dsa_topics")
    op.drop_table("skills")
    op.drop_table("career_paths")

    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
