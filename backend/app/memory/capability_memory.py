from sqlalchemy.orm import Session

from backend.app.memory.database import SessionLocal
from backend.app.models.capability_model import Capability


class CapabilityMemory:

    def create(
        self,
        name: str,
        category: str,
        description: str,
        available: bool = True,
        confidence: float = 0.5,
        source: str | None = None,
        limitations: str | None = None,
        verification_status: str = "unverified",
        functional_status: str = "unknown",
    ):
        db: Session = SessionLocal()

        try:
            capability = Capability(
                name=name,
                category=category,
                description=description,
                available=available,
                confidence=confidence,
                source=source,
                limitations=limitations,
                verification_status=verification_status,
                functional_status=functional_status,
            )

            db.add(capability)
            db.commit()
            db.refresh(capability)

            return capability
        finally:
            db.close()

    def get(self, capability_id: int):
        db: Session = SessionLocal()

        try:
            return db.query(Capability).filter(
                Capability.id == capability_id
            ).first()
        finally:
            db.close()

    def get_by_name(self, name: str):
        db: Session = SessionLocal()

        try:
            return db.query(Capability).filter(
                Capability.name == name
            ).first()
        finally:
            db.close()

    def list(
        self,
        category: str | None = None,
        available: bool | None = None,
        limit: int = 100,
    ):
        if limit < 1:
            return []

        db: Session = SessionLocal()

        try:
            query = db.query(Capability)

            if category is not None:
                query = query.filter(
                    Capability.category == category
                )

            if available is not None:
                query = query.filter(
                    Capability.available == available
                )

            return query.order_by(
                Capability.id.asc()
            ).limit(limit).all()

        finally:
            db.close()

    def update(self, capability_id: int, **fields):
        db: Session = SessionLocal()

        try:
            capability = db.query(Capability).filter(
                Capability.id == capability_id
            ).first()

            if capability is None:
                return None

            allowed = {
                "name",
                "category",
                "description",
                "available",
                "confidence",
                "source",
                "limitations",
                "verification_status",
                "functional_status",
            }

            for key, value in fields.items():
                if key in allowed:
                    setattr(capability, key, value)

            db.commit()
            db.refresh(capability)

            return capability

        finally:
            db.close()

    def delete(self, capability_id: int) -> bool:
        db: Session = SessionLocal()

        try:
            capability = db.query(Capability).filter(
                Capability.id == capability_id
            ).first()

            if capability is None:
                return False

            db.delete(capability)
            db.commit()

            return True

        finally:
            db.close()


capability_memory = CapabilityMemory()






