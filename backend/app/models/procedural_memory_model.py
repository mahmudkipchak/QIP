from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Float,
    Integer,
    String,
    Text,
)

from backend.app.memory.database import Base


class Skill(Base):
    __tablename__ = "skills"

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

    description = Column(
        Text,
        nullable=False,
    )

    domain = Column(
        String(255),
        nullable=True,
        index=True,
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


class Procedure(Base):
    __tablename__ = "procedures"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    skill_id = Column(
        Integer,
        ForeignKey(
            "skills.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    name = Column(
        String(255),
        nullable=False,
        index=True,
    )

    purpose = Column(
        Text,
        nullable=False,
    )

    preconditions = Column(
        Text,
        nullable=True,
    )

    expected_result = Column(
        Text,
        nullable=True,
    )

    failure_conditions = Column(
        Text,
        nullable=True,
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


class ProcedureStep(Base):
    __tablename__ = "procedure_steps"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    procedure_id = Column(
        Integer,
        ForeignKey(
            "procedures.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    step_order = Column(
        Integer,
        nullable=False,
    )

    instruction = Column(
        Text,
        nullable=False,
    )

    expected_result = Column(
        Text,
        nullable=True,
    )

    failure_condition = Column(
        Text,
        nullable=True,
    )

    created_at = Column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )



