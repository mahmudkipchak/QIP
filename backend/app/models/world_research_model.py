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


class WorldResearchRecord(Base):
    __tablename__ = "world_research"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    subject = Column(
        String(500),
        nullable=False,
        index=True,
    )

    source = Column(
        String(1000),
        nullable=True,
    )

    decision = Column(
        String(32),
        nullable=True,
        index=True,
    )

    confidence = Column(
        Float,
        nullable=False,
        default=0.0,
    )

    evidence = Column(
        Text,
        nullable=False,
        default="",
    )

    comparisons = Column(
        Text,
        nullable=False,
        default="",
    )

    measurements = Column(
        Text,
        nullable=False,
        default="",
    )

    cost_profile = Column(
        Text,
        nullable=False,
        default="",
    )

    risk_profile = Column(
        Text,
        nullable=False,
        default="",
    )

    created_at = Column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        index=True,
    )
