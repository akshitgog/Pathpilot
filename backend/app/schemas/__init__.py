"""Pydantic v2 DTO schemas package."""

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
from app.schemas.assessment import (
    AssessmentQuestionRead,
    AssessmentRead,
    AssessmentResponseSubmission,
    AssessmentResult,
    AssessmentSubmitRequest,
    SkillAssessmentResult,
)
from app.schemas.auth import (
    AuthResponse,
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    LoginRequest,
    LogoutRequest,
    MessageResponse,
    RefreshTokenRequest,
    RegisterRequest,
    ResetPasswordRequest,
    UserRead,
)
from app.schemas.career import CareerPathRead, CareerRequiredSkillRead
from app.schemas.dashboard import DashboardResponse
from app.schemas.mentor import (
    MentorMessageCreate,
    MentorMessageRead,
    MentorMessageTurnResponse,
    MentorSessionCreate,
    MentorSessionListResponse,
    MentorSessionMessagesResponse,
    MentorSessionRead,
)
from app.schemas.planner import (
    UpdateWeeklyPlanItemRequest,
    WeeklyPlanItemRead,
    WeeklyPlanRead,
)
from app.schemas.profile import StudentProfileRead, StudentProfileUpdate
from app.schemas.roadmap import (
    RecommendedActionRead,
    RoadmapGenerateRequest,
    RoadmapRead,
    RoadmapTaskPrerequisiteRead,
    RoadmapTaskRead,
    SemesterSummaryRead,
    TaskExplanationRead,
    TaskProgressUpdateRequest,
    TaskProgressUpdateResponse,
)
from app.schemas.skill import SkillRead
from app.schemas.skill_analysis import SkillAnalysisResponse, SkillGapItemRead

__all__ = [
    "AssessmentQuestionRead",
    "AssessmentRead",
    "AssessmentResponseSubmission",
    "AssessmentResult",
    "AssessmentSubmitRequest",
    "AuthResponse",
    "CareerPathRead",
    "CareerRequiredSkillRead",
    "DashboardResponse",
    "ForgotPasswordRequest",
    "ForgotPasswordResponse",
    "LoginRequest",
    "LogoutRequest",
    "MessageResponse",
    "RecommendedActionRead",
    "RefreshTokenRequest",
    "RegisterRequest",
    "ResetPasswordRequest",
    "RoadmapGenerateRequest",
    "RoadmapRead",
    "RoadmapTaskPrerequisiteRead",
    "RoadmapTaskRead",
    "SemesterSummaryRead",
    "SkillAnalysisResponse",
    "SkillAssessmentResult",
    "SkillGapItemRead",
    "SkillRead",
    "StudentProfileRead",
    "StudentProfileUpdate",
    "TaskExplanationRead",
    "TaskProgressUpdateRequest",
    "TaskProgressUpdateResponse",
    "UpdateWeeklyPlanItemRequest",
    "UserRead",
    "WeeklyPlanItemRead",
    "WeeklyPlanRead",
]
