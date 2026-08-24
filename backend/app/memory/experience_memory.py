import json

from sqlalchemy.orm import Session

from backend.app.memory.database import Base, SessionLocal, engine
from backend.app.models.repair_experience_model import RepairExperience


class ExperienceMemory:
    """
    Persistent memory of autonomous code-repair experience.

    Stores both failed and successful repair attempts.
    """

    def __init__(self):
        Base.metadata.create_all(
            bind=engine,
        )

    def save(
        self,
        error_type: str,
        error_message: str,
        diagnosis: dict,
        target_path: str,
        attempts: int,
        failed_patches: list,
        successful_patch=None,
        test_output: str | None = None,
    ) -> int:

        db: Session = SessionLocal()

        try:

            record = RepairExperience(
                error_type=error_type,
                error_message=error_message,
                diagnosis=json.dumps(
                    diagnosis,
                    ensure_ascii=False,
                ),
                target_path=target_path,
                attempts=attempts,
                failed_patches=json.dumps(
                    failed_patches,
                    ensure_ascii=False,
                ),
                successful_patch=(
                    json.dumps(
                        successful_patch,
                        ensure_ascii=False,
                    )
                    if successful_patch is not None
                    else None
                ),
                test_output=test_output,
            )

            db.add(record)
            db.commit()
            db.refresh(record)

            return record.id

        finally:
            db.close()

    def get(
        self,
        experience_id: int,
    ):

        db: Session = SessionLocal()

        try:
            return (
                db.query(RepairExperience)
                .filter(
                    RepairExperience.id
                    == experience_id
                )
                .first()
            )

        finally:
            db.close()

    def find_similar(
        self,
        error_type: str,
        error_message: str = "",
        limit: int = 5,
    ) -> list:

        if limit < 1:
            return []

        db: Session = SessionLocal()

        try:

            records = (
                db.query(RepairExperience)
                .filter(
                    RepairExperience.error_type
                    == error_type
                )
                .order_by(
                    RepairExperience.id.desc()
                )
                .limit(limit * 3)
                .all()
            )

            if not error_message:
                return records[:limit]

            message = error_message.lower()

            exact = []
            partial = []

            for record in records:

                stored = (
                    record.error_message
                    or ""
                ).lower()

                if stored == message:
                    exact.append(record)

                elif (
                    message in stored
                    or stored in message
                ):
                    partial.append(record)

            result = (
                exact
                + partial
            )

            if len(result) < limit:

                used = {
                    record.id
                    for record in result
                }

                for record in records:

                    if record.id not in used:

                        result.append(record)

                    if len(result) >= limit:
                        break

            return result[:limit]

        finally:
            db.close()

    def delete(
        self,
        experience_id: int,
    ) -> bool:

        db: Session = SessionLocal()

        try:

            record = (
                db.query(RepairExperience)
                .filter(
                    RepairExperience.id
                    == experience_id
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


experience_memory = ExperienceMemory()
