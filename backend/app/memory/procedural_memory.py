from sqlalchemy.orm import Session

from backend.app.memory.database import SessionLocal
from backend.app.models.procedural_memory_model import (
    Skill,
    Procedure,
    ProcedureStep,
)


class ProceduralMemory:

    def create_skill(
        self,
        name: str,
        description: str,
        domain: str | None = None,
        confidence: float = 0.5,
        importance: float = 0.5,
    ):
        db: Session = SessionLocal()
        try:
            skill = Skill(
                name=name,
                description=description,
                domain=domain,
                confidence=confidence,
                importance=importance,
            )
            db.add(skill)
            db.commit()
            db.refresh(skill)
            return skill
        finally:
            db.close()

    def get_skill(self, skill_id: int):
        db: Session = SessionLocal()
        try:
            return db.query(Skill).filter(
                Skill.id == skill_id
            ).first()
        finally:
            db.close()

    def list_skills(self, domain: str | None = None):
        db: Session = SessionLocal()
        try:
            query = db.query(Skill)

            if domain is not None:
                query = query.filter(
                    Skill.domain == domain
                )

            return query.order_by(
                Skill.id.asc()
            ).all()
        finally:
            db.close()

    def delete_skill(self, skill_id: int) -> bool:
        db: Session = SessionLocal()
        try:
            skill = db.query(Skill).filter(
                Skill.id == skill_id
            ).first()

            if skill is None:
                return False

            db.delete(skill)
            db.commit()
            return True
        finally:
            db.close()

    def create_procedure(
        self,
        skill_id: int,
        name: str,
        purpose: str,
        preconditions: str | None = None,
        expected_result: str | None = None,
        failure_conditions: str | None = None,
    ):
        db: Session = SessionLocal()
        try:
            procedure = Procedure(
                skill_id=skill_id,
                name=name,
                purpose=purpose,
                preconditions=preconditions,
                expected_result=expected_result,
                failure_conditions=failure_conditions,
            )
            db.add(procedure)
            db.commit()
            db.refresh(procedure)
            return procedure
        finally:
            db.close()

    def get_procedure(self, procedure_id: int):
        db: Session = SessionLocal()
        try:
            return db.query(Procedure).filter(
                Procedure.id == procedure_id
            ).first()
        finally:
            db.close()

    def list_procedures(self, skill_id: int | None = None):
        db: Session = SessionLocal()
        try:
            query = db.query(Procedure)

            if skill_id is not None:
                query = query.filter(
                    Procedure.skill_id == skill_id
                )

            return query.order_by(
                Procedure.id.asc()
            ).all()
        finally:
            db.close()

    def add_step(
        self,
        procedure_id: int,
        step_order: int,
        instruction: str,
        expected_result: str | None = None,
        failure_condition: str | None = None,
    ):
        db: Session = SessionLocal()
        try:
            step = ProcedureStep(
                procedure_id=procedure_id,
                step_order=step_order,
                instruction=instruction,
                expected_result=expected_result,
                failure_condition=failure_condition,
            )
            db.add(step)
            db.commit()
            db.refresh(step)
            return step
        finally:
            db.close()

    def get_steps(self, procedure_id: int):
        db: Session = SessionLocal()
        try:
            return db.query(
                ProcedureStep
            ).filter(
                ProcedureStep.procedure_id == procedure_id
            ).order_by(
                ProcedureStep.step_order.asc()
            ).all()
        finally:
            db.close()

    def delete_procedure(self, procedure_id: int) -> bool:
        db: Session = SessionLocal()
        try:
            procedure = db.query(Procedure).filter(
                Procedure.id == procedure_id
            ).first()

            if procedure is None:
                return False

            db.query(ProcedureStep).filter(
                ProcedureStep.procedure_id == procedure_id
            ).delete(
                synchronize_session=False
            )

            db.delete(procedure)
            db.commit()
            return True
        finally:
            db.close()


procedural_memory = ProceduralMemory()
