from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    DateTime,
    Float,
    Integer,
    String,
    Text,
)

from backend.app.memory.database import Base


class BrainMemory(Base):
    """
    Persistent long-term memory for the QIP brain.

    This table is intentionally separate from:
    - legacy MemoryRecord
    - RepairExperience
    - provider performance memory
    """

    __tablename__ = "brain_memories"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    memory_type = Column(
        String(64),
        nullable=False,
        index=True,
    )

    title = Column(
        String(500),
        nullable=False,
    )

    content = Column(
        Text,
        nullable=False,
    )

    source = Column(
        String(1000),
        nullable=True,
    )

    source_type = Column(
        String(64),
        nullable=True,
    )

    confidence = Column(
        Float,
        nullable=False,
        default=0.5,
    )

    importance = Column(
        Float,
        nullable=False,
        default=0.5,
    )

    status = Column(
        String(64),
        nullable=False,
        default="active",
        index=True,
    )

    version = Column(
        Integer,
        nullable=False,
        default=1,
    )

    created_at = Column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    updated_at = Column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

