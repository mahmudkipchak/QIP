from backend.app.memory.database import Base, SessionLocal, engine
from backend.app.models.procedural_memory_model import (
    Skill,
    Procedure,
    ProcedureStep,
)


def test_procedural_memory_crud():

    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    skill = None
    procedure = None

    try:
        skill = Skill(
            name="pytest_skill",
            description="Test procedural skill",
            domain="testing",
            confidence=0.8,
            importance=0.7,
        )

        db.add(skill)
        db.commit()
        db.refresh(skill)

        assert skill.id is not None
        assert skill.confidence == 0.8
        assert skill.importance == 0.7

        procedure = Procedure(
            skill_id=skill.id,
            name="pytest_procedure",
            purpose="Verify procedural memory",
            preconditions="Database available",
            expected_result="Procedure succeeds",
            failure_conditions="Database unavailable",
        )

        db.add(procedure)
        db.commit()
        db.refresh(procedure)

        assert procedure.id is not None
        assert procedure.skill_id == skill.id

        step1 = ProcedureStep(
            procedure_id=procedure.id,
            step_order=1,
            instruction="Initialize test",
            expected_result="Test initialized",
            failure_condition="Initialization fails",
        )

        step2 = ProcedureStep(
            procedure_id=procedure.id,
            step_order=2,
            instruction="Execute operation",
            expected_result="Operation succeeds",
            failure_condition="Operation fails",
        )

        db.add_all([step1, step2])
        db.commit()

        steps = (
            db.query(ProcedureStep)
            .filter(
                ProcedureStep.procedure_id == procedure.id
            )
            .order_by(
                ProcedureStep.step_order.asc()
            )
            .all()
        )

        assert len(steps) == 2
        assert steps[0].step_order == 1
        assert steps[1].step_order == 2
        assert steps[0].instruction == "Initialize test"
        assert steps[1].instruction == "Execute operation"

        procedure.purpose = "Updated procedural purpose"
        procedure.version = 2

        db.commit()
        db.refresh(procedure)

        assert procedure.purpose == "Updated procedural purpose"
        assert procedure.version == 2

    finally:
        if procedure is not None:
            db.query(ProcedureStep).filter(
                ProcedureStep.procedure_id == procedure.id
            ).delete(
                synchronize_session=False
            )

            db.query(Procedure).filter(
                Procedure.id == procedure.id
            ).delete(
                synchronize_session=False
            )

        if skill is not None:
            db.query(Skill).filter(
                Skill.id == skill.id
            ).delete(
                synchronize_session=False
            )

        db.commit()
        db.close()
