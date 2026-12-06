"""SQLAlchemy 2.0 engine, declarative base, and session dependency."""

from collections.abc import Generator
import importlib.util

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings


class Base(DeclarativeBase):
    """Declarative base for all PathPilot ORM models."""


def resolve_database_url(url: str) -> str:
    """Fallback to psycopg2 only when psycopg (v3) is not installed locally."""
    if (
        url.startswith("postgresql+psycopg://")
        and importlib.util.find_spec("psycopg") is None
        and importlib.util.find_spec("psycopg2") is not None
    ):
        return url.replace("postgresql+psycopg://", "postgresql+psycopg2://", 1)
    return url


def build_engine(database_url: str | None = None) -> Engine:
    """Build a SQLAlchemy 2.0 Engine for PostgreSQL or SQLite."""
    settings = get_settings()
    url = resolve_database_url(database_url or settings.DATABASE_URL)
    if url.startswith("sqlite"):
        return create_engine(
            url,
            connect_args={"check_same_thread": False},
            future=True,
        )
    return create_engine(
        url,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
        future=True,
    )


engine = build_engine()
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
    class_=Session,
)


def configure_database(database_url: str) -> Engine:
    """Reconfigure module-level engine and SessionLocal (useful for tests)."""
    global engine
    engine.dispose()
    engine = build_engine(database_url)
    SessionLocal.configure(bind=engine)
    return engine


def get_db() -> Generator[Session, None, None]:
    """Yield a database session and ensure it is closed after the request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
