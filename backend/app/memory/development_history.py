from sqlalchemy.orm import Session

from backend.app.memory.database import SessionLocal
from backend.app.models.development_history_model import DevelopmentHistory


class DevelopmentHistoryMemory:

    def record(
        self,
        event_type: str,
        title: str,
        description: str,
        reason: str | None = None,
        component: str | None = None,
        result: str | None = None,
        version: str | None = None,
    ):
        db: Session = SessionLocal()

        try:
            event = DevelopmentHistory(
                event_type=event_type,
                title=title,
                description=description,
                reason=reason,
                component=component,
                result=result,
                version=version,
            )

            db.add(event)
            db.commit()
            db.refresh(event)

            return event
        finally:
            db.close()

    def get(self, event_id: int):
        db: Session = SessionLocal()

        try:
            return db.query(
                DevelopmentHistory
            ).filter(
                DevelopmentHistory.id == event_id
            ).first()
        finally:
            db.close()

    def list(
        self,
        event_type: str | None = None,
        component: str | None = None,
        limit: int = 100,
    ):
        if limit < 1:
            return []

        db: Session = SessionLocal()

        try:
            query = db.query(
                DevelopmentHistory
            )

            if event_type is not None:
                query = query.filter(
                    DevelopmentHistory.event_type
                    == event_type
                )

            if component is not None:
                query = query.filter(
                    DevelopmentHistory.component
                    == component
                )

            return query.order_by(
                DevelopmentHistory.id.desc()
            ).limit(limit).all()

        finally:
            db.close()

    def delete(self, event_id: int) -> bool:
        db: Session = SessionLocal()

        try:
            event = db.query(
                DevelopmentHistory
            ).filter(
                DevelopmentHistory.id == event_id
            ).first()

            if event is None:
                return False

            db.delete(event)
            db.commit()

            return True

        finally:
            db.close()


development_history = DevelopmentHistoryMemory()


