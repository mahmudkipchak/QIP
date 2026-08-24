from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    DateTime,
    Integer,
    String,
    Text,
)

from backend.app.memory.database import Base


class DevelopmentHistory(Base):
    __tablename__ = "development_history"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    event_type = Column(
        String(64),
        nullable=False,
        index=True,
    )

    title = Column(
        String(500),
        nullable=False,
    )

    description = Column(
        Text,
        nullable=False,
    )

    component = Column(
        String(500),
        nullable=True,
        index=True,
    )

    reason = Column(
        Text,
        nullable=True,
    )

    result = Column(
        Text,
        nullable=True,
    )

    version = Column(
        String(64),
        nullable=True,
    )

    created_at = Column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        index=True,
    )

