from fastapi import APIRouter

from backend.app.memory.memory_manager import memory_manager

router = APIRouter(
    prefix="/memory",
    tags=["Memory"],
)


@router.post("/remember")
def remember(key: str, value: str):
    memory_manager.remember(key, value)

    return {
        "status": "saved",
        "key": key,
        "value": value,
    }


@router.get("/recall")
def recall(key: str):
    return {
        "key": key,
        "value": memory_manager.recall(key),
    }

@router.post("/skills")
def create_skill(
    name: str,
    description: str,
    domain: str | None = None,
    confidence: float = 0.5,
    importance: float = 0.5,
):
    skill = memory_manager.create_skill(
        name,
        description,
        domain,
        confidence,
        importance,
    )

    return {
        "id": skill.id,
        "name": skill.name,
        "description": skill.description,
        "domain": skill.domain,
        "confidence": skill.confidence,
        "importance": skill.importance,
        "status": skill.status,
        "version": skill.version,
    }


@router.get("/skills")
def list_skills():
    skills = memory_manager.list_skills()

    return [
        {
            "id": skill.id,
            "name": skill.name,
            "description": skill.description,
            "domain": skill.domain,
            "confidence": skill.confidence,
            "importance": skill.importance,
            "status": skill.status,
            "version": skill.version,
        }
        for skill in skills
    ]


@router.get("/skills/{skill_id}")
def get_skill(skill_id: int):
    skill = memory_manager.get_skill(skill_id)

    if skill is None:
        return {
            "error": "skill_not_found",
            "id": skill_id,
        }

    return {
        "id": skill.id,
        "name": skill.name,
        "description": skill.description,
        "domain": skill.domain,
        "confidence": skill.confidence,
        "importance": skill.importance,
        "status": skill.status,
        "version": skill.version,
    }


@router.delete("/skills/{skill_id}")
def delete_skill(skill_id: int):
    return {
        "deleted": memory_manager.delete_skill(
            skill_id
        ),
        "id": skill_id,
    }


@router.post("/procedures")
def create_procedure(
    skill_id: int,
    name: str,
    purpose: str,
    preconditions: str | None = None,
    expected_result: str | None = None,
    failure_conditions: str | None = None,
):
    procedure = memory_manager.create_procedure(
        skill_id,
        name,
        purpose,
        preconditions,
        expected_result,
        failure_conditions,
    )

    return {
        "id": procedure.id,
        "skill_id": procedure.skill_id,
        "name": procedure.name,
        "purpose": procedure.purpose,
        "preconditions": procedure.preconditions,
        "expected_result": procedure.expected_result,
        "failure_conditions": procedure.failure_conditions,
        "status": procedure.status,
        "version": procedure.version,
    }


@router.get("/procedures")
def list_procedures():
    procedures = memory_manager.list_procedures()

    return [
        {
            "id": procedure.id,
            "skill_id": procedure.skill_id,
            "name": procedure.name,
            "purpose": procedure.purpose,
            "status": procedure.status,
            "version": procedure.version,
        }
        for procedure in procedures
    ]


@router.get("/procedures/{procedure_id}")
def get_procedure(procedure_id: int):
    procedure = memory_manager.get_procedure(
        procedure_id
    )

    if procedure is None:
        return {
            "error": "procedure_not_found",
            "id": procedure_id,
        }

    return {
        "id": procedure.id,
        "skill_id": procedure.skill_id,
        "name": procedure.name,
        "purpose": procedure.purpose,
        "preconditions": procedure.preconditions,
        "expected_result": procedure.expected_result,
        "failure_conditions": procedure.failure_conditions,
        "status": procedure.status,
        "version": procedure.version,
    }


@router.post("/procedures/{procedure_id}/steps")
def add_procedure_step(
    procedure_id: int,
    step_order: int,
    instruction: str,
    expected_result: str | None = None,
    failure_condition: str | None = None,
):
    step = memory_manager.add_procedure_step(
        procedure_id,
        step_order,
        instruction,
        expected_result,
        failure_condition,
    )

    return {
        "id": step.id,
        "procedure_id": step.procedure_id,
        "step_order": step.step_order,
        "instruction": step.instruction,
        "expected_result": step.expected_result,
        "failure_condition": step.failure_condition,
    }


@router.get("/procedures/{procedure_id}/steps")
def get_procedure_steps(procedure_id: int):
    steps = memory_manager.get_procedure_steps(
        procedure_id
    )

    return [
        {
            "id": step.id,
            "procedure_id": step.procedure_id,
            "step_order": step.step_order,
            "instruction": step.instruction,
            "expected_result": step.expected_result,
            "failure_condition": step.failure_condition,
        }
        for step in steps
    ]


@router.delete("/procedures/{procedure_id}")
def delete_procedure(procedure_id: int):
    return {
        "deleted": memory_manager.delete_procedure(
            procedure_id
        ),
        "id": procedure_id,
    }


@router.post("/development")
def record_development(
    event_type: str,
    title: str,
    description: str,
    reason: str | None = None,
    component: str | None = None,
    result: str | None = None,
    version: str | None = None,
):
    event = memory_manager.record_development(
        event_type=event_type,
        title=title,
        description=description,
        reason=reason,
        component=component,
        result=result,
        version=version,
    )

    return {
        "id": event.id,
        "event_type": event.event_type,
        "title": event.title,
        "description": event.description,
        "reason": event.reason,
        "component": event.component,
        "result": event.result,
        "version": event.version,
    }


@router.get("/development")
def list_development_history(
    event_type: str | None = None,
    component: str | None = None,
    limit: int = 100,
):
    events = memory_manager.list_development_history(
        event_type=event_type,
        component=component,
        limit=limit,
    )

    return [
        {
            "id": event.id,
            "event_type": event.event_type,
            "title": event.title,
            "description": event.description,
            "reason": event.reason,
            "component": event.component,
            "result": event.result,
            "version": event.version,
        }
        for event in events
    ]


@router.get("/development/{event_id}")
def get_development_event(event_id: int):
    event = memory_manager.get_development_event(
        event_id
    )

    if event is None:
        return {
            "error": "development_event_not_found",
            "id": event_id,
        }

    return {
        "id": event.id,
        "event_type": event.event_type,
        "title": event.title,
        "description": event.description,
        "reason": event.reason,
        "component": event.component,
        "result": event.result,
        "version": event.version,
    }


@router.delete("/development/{event_id}")
def delete_development_event(event_id: int):
    return {
        "deleted": memory_manager.delete_development_event(
            event_id
        ),
        "id": event_id,
    }
