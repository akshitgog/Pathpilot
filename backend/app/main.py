"""FastAPI application factory, CORS middleware, exception handlers, and API router mount."""

from fastapi import Depends, FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.database import get_db
from app.core.exceptions import register_exception_handlers


def create_app() -> FastAPI:
    """Create and configure the PathPilot FastAPI application."""
    settings = get_settings()

    application = FastAPI(
        title=settings.APP_NAME,
        version="0.1.0",
        description="PathPilot — Personalized 4-Year B.Tech Academic & Career Roadmap API",
        docs_url="/docs" if settings.is_development else None,
        redoc_url="/redoc" if settings.is_development else None,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(application)

    def _health_check(db: Session = Depends(get_db)):
        try:
            db.execute(text("SELECT 1"))
            return {
                "status": "ok",
                "database": "connected",
                "environment": settings.APP_ENV,
            }
        except SQLAlchemyError:
            return JSONResponse(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                content={
                    "status": "degraded",
                    "database": "unavailable",
                    "environment": settings.APP_ENV,
                },
            )

    application.add_api_route(
        f"{settings.API_V1_PREFIX}/health",
        _health_check,
        methods=["GET"],
        tags=["health"],
        summary="Service and database health check",
    )
    application.add_api_route(
        "/health",
        _health_check,
        methods=["GET"],
        include_in_schema=False,
    )

    application.include_router(api_router, prefix=settings.API_V1_PREFIX)

    return application


app = create_app()
