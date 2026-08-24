from datetime import datetime, timezone

from sqlalchemy.orm import Session

from backend.app.memory.database import SessionLocal
from backend.app.models.brain_memory_model import BrainMemory


class BrainMemoryStore:
    """
    Persistent memory store for the QIP brain.

    This layer is independent from:
    - MemoryRecord
    - RepairExperience
    - legacy provider performance persistence
    """

    VALID_TYPES = {
        "fact",
        "observation",
        "discovery",
        "lesson",
        "insight",
        "reflection",
        "weakness",
        "improvement",
        "goal",
        "source",
        "provider_performance",
    }

    def save(
        self,
        memory_type: str,
        title: str,
        content: str,
        source: str | None = None,
        source_type: str | None = None,
        confidence: float = 0.5,
        importance: float = 0.5,
        status: str = "active",
    ) -> int:

        if memory_type not in self.VALID_TYPES:
            raise ValueError(
                f"Unsupported memory type: {memory_type}"
            )

        if not title.strip():
            raise ValueError(
                "Memory title cannot be empty."
            )

        if not content.strip():
            raise ValueError(
                "Memory content cannot be empty."
            )

        if not 0.0 <= confidence <= 1.0:
            raise ValueError(
                "confidence must be between 0 and 1."
            )

        if not 0.0 <= importance <= 1.0:
            raise ValueError(
                "importance must be between 0 and 1."
            )

        db: Session = SessionLocal()

        try:
            record = BrainMemory(
                memory_type=memory_type,
                title=title.strip(),
                content=content.strip(),
                source=source,
                source_type=source_type,
                confidence=confidence,
                importance=importance,
                status=status,
            )

            db.add(record)
            db.commit()
            db.refresh(record)

            return record.id

        finally:
            db.close()

    def get(
        self,
        memory_id: int,
    ):
        db: Session = SessionLocal()

        try:
            return (
                db.query(BrainMemory)
                .filter(
                    BrainMemory.id == memory_id
                )
                .first()
            )

        finally:
            db.close()

    def search(
        self,
        query: str,
        memory_type: str | None = None,
        limit: int = 10,
    ) -> list:

        if limit < 1:
            return []

        query = query.strip()

        if not query:
            return []

        db: Session = SessionLocal()

        try:
            base_query = (
                db.query(BrainMemory)
                .filter(
                    BrainMemory.status == "active"
                )
            )

            if memory_type is not None:
                if memory_type not in self.VALID_TYPES:
                    raise ValueError(
                        f"Unsupported memory type: "
                        f"{memory_type}"
                    )

                base_query = base_query.filter(
                    BrainMemory.memory_type
                    == memory_type
                )

            pattern = f"%{query}%"

            records = (
                base_query
                .filter(
                    (
                        BrainMemory.title.ilike(pattern)
                        | BrainMemory.content.ilike(pattern)
                    )
                )
                .order_by(
                    BrainMemory.importance.desc(),
                    BrainMemory.confidence.desc(),
                    BrainMemory.updated_at.desc(),
                )
                .limit(limit)
                .all()
            )

            return records

        finally:
            db.close()

    def list_recent(
        self,
        memory_type: str | None = None,
        limit: int = 20,
    ) -> list:

        if limit < 1:
            return []

        db: Session = SessionLocal()

        try:
            query = (
                db.query(BrainMemory)
                .filter(
                    BrainMemory.status == "active"
                )
            )

            if memory_type is not None:
                if memory_type not in self.VALID_TYPES:
                    raise ValueError(
                        f"Unsupported memory type: "
                        f"{memory_type}"
                    )

                query = query.filter(
                    BrainMemory.memory_type
                    == memory_type
                )

            return (
                query
                .order_by(
                    BrainMemory.updated_at.desc()
                )
                .limit(limit)
                .all()
            )

        finally:
            db.close()

    def update(
        self,
        memory_id: int,
        *,
        content: str | None = None,
        confidence: float | None = None,
        importance: float | None = None,
        status: str | None = None,
        source: str | None = None,
        source_type: str | None = None,
    ) -> bool:

        db: Session = SessionLocal()

        try:
            record = (
                db.query(BrainMemory)
                .filter(
                    BrainMemory.id == memory_id
                )
                .first()
            )

            if record is None:
                return False

            if content is not None:
                if not content.strip():
                    raise ValueError(
                        "Memory content cannot be empty."
                    )

                record.content = content.strip()

            if confidence is not None:
                if not 0.0 <= confidence <= 1.0:
                    raise ValueError(
                        "confidence must be between 0 and 1."
                    )

                record.confidence = confidence

            if importance is not None:
                if not 0.0 <= importance <= 1.0:
                    raise ValueError(
                        "importance must be between 0 and 1."
                    )

                record.importance = importance

            if status is not None:
                record.status = status

            if source is not None:
                record.source = source

            if source_type is not None:
                record.source_type = source_type

            record.version += 1
            record.updated_at = datetime.now(
                timezone.utc
            )

            db.commit()

            return True

        finally:
            db.close()

    def delete(
        self,
        memory_id: int,
    ) -> bool:

        db: Session = SessionLocal()

        try:
            record = (
                db.query(BrainMemory)
                .filter(
                    BrainMemory.id == memory_id
                )
                .first()
            )

            if record is None:
                return False

            db.delete(record)
            db.commit()

            return True

        finally:
            db.close()


brain_memory_store = BrainMemoryStore()



