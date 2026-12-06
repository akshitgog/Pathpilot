"""Export all SQLAlchemy ORM models so Alembic and services discover full metadata."""

from app.models.assessment import (
    Assessment,
    AssessmentAttempt,
    AssessmentQuestion,
    AssessmentResponse,
    StudentSkill,
)
from app.models.career_prep import (
    CompanyProfile,
    DsaProblem,
    DsaTopic,
    Opportunity,
    StudentCompanyPrep,
    StudentDsaProgress,
    StudentOpportunityProgress,
)
from app.models.mentor import (
    AiChatMessage,
    AiChatSession,
    AiProviderConfig,
    RecommendationLog,
)
from app.models.planner import WeeklyPlan, WeeklyPlanItem
from app.models.resources import (
    LearningResource,
    Project,
    ProjectSkill,
    StudentProject,
)
from app.models.roadmap import (
    Roadmap,
    RoadmapTask,
    RoadmapTaskDependency,
    StudentProgress,
    TaskPrerequisite,
    TaskTemplate,
)
from app.models.taxonomy import (
    CareerPath,
    CareerSkill,
    Skill,
    SkillAlias,
    SkillPrerequisite,
)
from app.models.user import PasswordResetToken, StudentProfile, User

__all__ = [
    "AiChatMessage",
    "AiChatSession",
    "AiProviderConfig",
    "Assessment",
    "AssessmentAttempt",
    "AssessmentQuestion",
    "AssessmentResponse",
    "CareerPath",
    "CareerSkill",
    "CompanyProfile",
    "DsaProblem",
    "DsaTopic",
    "LearningResource",
    "Opportunity",
    "PasswordResetToken",
    "Project",
    "ProjectSkill",
    "RecommendationLog",
    "Roadmap",
    "RoadmapTask",
    "RoadmapTaskDependency",
    "Skill",
    "SkillAlias",
    "SkillPrerequisite",
    "StudentCompanyPrep",
    "StudentDsaProgress",
    "StudentOpportunityProgress",
    "StudentProfile",
    "StudentProgress",
    "StudentProject",
    "StudentSkill",
    "TaskPrerequisite",
    "TaskTemplate",
    "User",
    "WeeklyPlan",
    "WeeklyPlanItem",
]
