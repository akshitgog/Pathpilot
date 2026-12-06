"""Admin Console endpoints (RBAC guarded by require_admin)."""

from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_admin
from app.models.user import User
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
from app.services import admin_service

router = APIRouter(
    prefix="/admin",
    tags=["admin"],
    dependencies=[Depends(require_admin)],
)


@router.get("/ai-config", response_model=AiProviderConfigRead, summary="Get AI provider config")
def get_ai_config(db: Session = Depends(get_db)) -> AiProviderConfigRead:
    return admin_service.get_ai_config(db)


@router.put("/ai-config", response_model=AiProviderConfigRead, summary="Update AI provider config")
def update_ai_config(
    payload: AiProviderConfigUpdate,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AiProviderConfigRead:
    return admin_service.update_ai_config(db, admin_user, payload)


@router.get("/ai-health", response_model=AiHealthResponse, summary="Check LiteLLM gateway health")
async def get_ai_health(db: Session = Depends(get_db)) -> AiHealthResponse:
    return await admin_service.check_ai_health(db)


@router.get("/metrics", response_model=AdminMetricsResponse, summary="Get platform entity counts")
def get_metrics(db: Session = Depends(get_db)) -> AdminMetricsResponse:
    return admin_service.get_metrics(db)


@router.get("/users", response_model=AdminUserListResponse, summary="List platform users")
def list_users(db: Session = Depends(get_db)) -> AdminUserListResponse:
    return admin_service.list_users(db)


@router.patch("/users/{user_id}", response_model=AdminUserRead, summary="Update user status/role")
def update_user(
    user_id: UUID,
    payload: AdminUserUpdate,
    db: Session = Depends(get_db),
) -> AdminUserRead:
    return admin_service.update_user(db, user_id, payload)


# --- Resources CRUD ---


@router.post(
    "/resources",
    response_model=AdminResourceRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a learning resource",
)
def create_resource(
    payload: AdminResourceCreate,
    db: Session = Depends(get_db),
) -> AdminResourceRead:
    return admin_service.create_resource(db, payload)


@router.put(
    "/resources/{resource_id}",
    response_model=AdminResourceRead,
    summary="Update a learning resource",
)
def update_resource(
    resource_id: UUID,
    payload: AdminResourceUpdate,
    db: Session = Depends(get_db),
) -> AdminResourceRead:
    return admin_service.update_resource(db, resource_id, payload)


@router.delete(
    "/resources/{resource_id}",
    response_model=AdminDeleteResponse,
    summary="Delete a learning resource",
)
def delete_resource(
    resource_id: UUID,
    db: Session = Depends(get_db),
) -> AdminDeleteResponse:
    return admin_service.delete_resource(db, resource_id)


# --- Projects CRUD ---


@router.post(
    "/projects",
    response_model=AdminProjectRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a project recommendation",
)
def create_project(
    payload: AdminProjectCreate,
    db: Session = Depends(get_db),
) -> AdminProjectRead:
    return admin_service.create_project(db, payload)


@router.put(
    "/projects/{project_id}",
    response_model=AdminProjectRead,
    summary="Update a project recommendation",
)
def update_project(
    project_id: UUID,
    payload: AdminProjectUpdate,
    db: Session = Depends(get_db),
) -> AdminProjectRead:
    return admin_service.update_project(db, project_id, payload)


@router.delete(
    "/projects/{project_id}",
    response_model=AdminDeleteResponse,
    summary="Delete a project recommendation",
)
def delete_project(
    project_id: UUID,
    db: Session = Depends(get_db),
) -> AdminDeleteResponse:
    return admin_service.delete_project(db, project_id)


# --- Companies CRUD ---


@router.post(
    "/companies",
    response_model=AdminCompanyRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a company placement profile",
)
def create_company(
    payload: AdminCompanyCreate,
    db: Session = Depends(get_db),
) -> AdminCompanyRead:
    return admin_service.create_company(db, payload)


@router.put(
    "/companies/{company_id}",
    response_model=AdminCompanyRead,
    summary="Update a company placement profile",
)
def update_company(
    company_id: UUID,
    payload: AdminCompanyUpdate,
    db: Session = Depends(get_db),
) -> AdminCompanyRead:
    return admin_service.update_company(db, company_id, payload)


@router.delete(
    "/companies/{company_id}",
    response_model=AdminDeleteResponse,
    summary="Delete a company placement profile",
)
def delete_company(
    company_id: UUID,
    db: Session = Depends(get_db),
) -> AdminDeleteResponse:
    return admin_service.delete_company(db, company_id)


# --- Careers CRUD ---


@router.post(
    "/careers",
    response_model=CareerPathRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a career path",
)
def create_career(
    payload: AdminCareerCreate,
    db: Session = Depends(get_db),
) -> CareerPathRead:
    return admin_service.create_career(db, payload)


@router.put(
    "/careers/{career_id}",
    response_model=CareerPathRead,
    summary="Update a career path",
)
def update_career(
    career_id: UUID,
    payload: AdminCareerUpdate,
    db: Session = Depends(get_db),
) -> CareerPathRead:
    return admin_service.update_career(db, career_id, payload)


@router.delete(
    "/careers/{career_id}",
    response_model=AdminDeleteResponse,
    summary="Delete a career path",
)
def delete_career(
    career_id: UUID,
    db: Session = Depends(get_db),
) -> AdminDeleteResponse:
    return admin_service.delete_career(db, career_id)
