from sqlalchemy import Column, DateTime, Integer, String, Text
from datetime import datetime, timezone

from backend.app.memory.database import Base


class RepairExperience(Base):
    __tablename__ = "repair_experiences"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    error_type = Column(
        String(255),
        nullable=False,
        index=True,
    )

    error_message = Column(
        Text,
        nullable=False,
    )

    diagnosis = Column(
        Text,
        nullable=False,
    )

    target_path = Column(
        String(1000),
        nullable=False,
    )

    attempts = Column(
        Integer,
        nullable=False,
        default=1,
    )

    failed_patches = Column(
        Text,
        nullable=False,
        default="[]",
    )

    successful_patch = Column(
        Text,
        nullable=True,
    )

    test_output = Column(
        Text,
        nullable=True,
    )

    created_at = Column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
