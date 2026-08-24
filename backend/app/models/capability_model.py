from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    Integer,
    String,
    Text,
)

from backend.app.memory.database import Base


class Capability(Base):
    __tablename__ = "capabilities"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    name = Column(
        String(255),
        nullable=False,
        unique=True,
        index=True,
    )

    category = Column(
        String(128),
        nullable=False,
        index=True,
    )

    description = Column(
        Text,
        nullable=False,
    )

    available = Column(
        Boolean,
        nullable=False,
        default=True,
        index=True,
    )

    confidence = Column(
        Float,
        nullable=False,
        default=0.5,
    )

    source = Column(
        String(255),
        nullable=True,
    )

    limitations = Column(
        Text,
        nullable=True,
    )

    verification_status = Column(
        String(32),
        nullable=False,
        default="unverified",
        index=True,
    )

    functional_status = Column(
        String(32),
        nullable=False,
        default="unknown",
        index=True,
    )

    last_verified_at = Column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )


