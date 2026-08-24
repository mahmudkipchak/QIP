import json

from sqlalchemy.orm import Session

from backend.app.memory.database import SessionLocal
from backend.app.models.world_research_model import WorldResearchRecord


class WorldResearchMemory:

    def create(
        self,
        subject: str,
        source: str | None = None,
        decision: str | None = None,
        confidence: float = 0.0,
        evidence: list | None = None,
        comparisons: list | None = None,
        measurements: list | None = None,
        cost_profile: dict | None = None,
        risk_profile: dict | None = None,
    ):

        db: Session = SessionLocal()

        try:
            record = WorldResearchRecord(
                subject=subject,
                source=source,
                decision=decision,
                confidence=confidence,
                evidence=json.dumps(
                    evidence or [],
                    default=str,
                ),
                comparisons=json.dumps(
                    comparisons or [],
                    default=str,
                ),
                measurements=json.dumps(
                    measurements or [],
                    default=str,
                ),
                cost_profile=json.dumps(
                    cost_profile or {},
                    default=str,
                ),
                risk_profile=json.dumps(
                    risk_profile or {},
                    default=str,
                ),
            )

            db.add(record)
            db.commit()
            db.refresh(record)

            return record

        finally:
            db.close()

    def get(
        self,
        record_id: int,
    ):

        db: Session = SessionLocal()

        try:
            return db.query(
                WorldResearchRecord
            ).filter(
                WorldResearchRecord.id == record_id
            ).first()

        finally:
            db.close()

    def list(
        self,
        subject: str | None = None,
        limit: int = 100,
    ):

        if limit < 1:
            return []

        db: Session = SessionLocal()

        try:
            query = db.query(
                WorldResearchRecord
            )

            if subject is not None:
                query = query.filter(
                    WorldResearchRecord.subject == subject
                )

            return query.order_by(
                WorldResearchRecord.id.desc()
            ).limit(limit).all()

        finally:
            db.close()

    def latest(
        self,
        subject: str,
    ):
        db: Session = SessionLocal()

        try:
            return db.query(
                WorldResearchRecord
            ).filter(
                WorldResearchRecord.subject == subject
            ).order_by(
                WorldResearchRecord.id.desc()
            ).first()

        finally:
            db.close()

    def delete(
        self,
        record_id: int,
    ) -> bool:

        db: Session = SessionLocal()

        try:
            record = db.query(
                WorldResearchRecord
            ).filter(
                WorldResearchRecord.id == record_id
            ).first()

            if record is None:
                return False

            db.delete(record)
            db.commit()

            return True

        finally:
            db.close()


world_research_memory = WorldResearchMemory()
