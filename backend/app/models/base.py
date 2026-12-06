"""Shared SQLAlchemy 2.0 column types and timestamp helpers for ORM models."""

from datetime import datetime, timezone
from typing import Annotated
import uuid

from sqlalchemy import JSON, DateTime, Text, Uuid
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import mapped_column


def utc_now() -> datetime:
    """Return timezone-aware UTC datetime."""
    return datetime.now(timezone.utc)


UUID_PK = Annotated[
    uuid.UUID,
    mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4),
]

JSONBType = JSON().with_variant(JSONB(), "postgresql")
TextArrayType = ARRAY(Text).with_variant(JSON(), "sqlite")


def utc_timestamp(*, nullable: bool = False, onupdate: bool = False):
    """Create a timezone-aware UTC DateTime column."""
    return mapped_column(
        DateTime(timezone=True),
        default=utc_now if not nullable else None,
        onupdate=utc_now if onupdate else None,
        nullable=nullable,
    )
