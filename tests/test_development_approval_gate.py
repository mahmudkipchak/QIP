def test_development_approval_gate_rejects_proposed_task():

    from backend.app.intelligence.development_planner import (
        DevelopmentTask,
    )
    from backend.app.intelligence.development_approval_gate import (
        development_approval_gate,
    )

    task = DevelopmentTask(
        title="Improve reasoning",
        objective="Improve measured reasoning performance.",
        priority=0.8,
        status="proposed",
        evidence=[
            "world_research: reasoning_quality",
        ],
        gap_type="improvable",
        capability="reasoning",
        why="Measured performance is below target.",
        expected_benefit="Improve reasoning quality.",
        risk=0.1,
        dependencies=[],
        files=[],
        implementation_plan=[
            "Inspect the affected capability.",
        ],
        test_plan=[
            "Run regression tests.",
        ],
        rollback_plan=[
            "Restore previous implementation.",
        ],
    )

    decision = development_approval_gate.evaluate(
        task,
    )

    assert decision.approved is False
    assert decision.status == "pending"
def test_development_approval_gate_accepts_approved_task():

    from backend.app.intelligence.development_planner import (
        DevelopmentTask,
    )
    from backend.app.intelligence.development_approval_gate import (
        development_approval_gate,
    )

    task = DevelopmentTask(
        title="Improve reasoning",
        objective="Improve measured reasoning performance.",
        priority=0.8,
        status="approved",
        evidence=[
            "world_research: reasoning_quality",
        ],
        gap_type="improvable",
        capability="reasoning",
        why="Measured performance is below target.",
        expected_benefit="Improve reasoning quality.",
        risk=0.1,
        dependencies=[],
        files=[],
        implementation_plan=[
            "Inspect the affected capability.",
        ],
        test_plan=[
            "Run regression tests.",
        ],
        rollback_plan=[
            "Restore previous implementation.",
        ],
    )

    original_status = task.status

    decision = development_approval_gate.evaluate(
        task,
    )

    assert decision.approved is True
    assert decision.status == "approved"
    assert task.status == original_status
def test_approved_development_task_can_enter_autonomous_pipeline():

    from backend.app.intelligence.development_planner import (
        DevelopmentTask,
    )
    from backend.app.intelligence.development_approval_gate import (
        development_approval_gate,
    )
    from backend.app.intelligence.development_task_adapter import (
        development_task_adapter,
    )
    from backend.app.intelligence.autonomous_task import (
        AutonomousTask,
    )

    task = DevelopmentTask(
        title="Improve reasoning",
        objective="Improve measured reasoning performance.",
        priority=0.8,
        status="approved",
        evidence=[
            "world_research: reasoning_quality",
        ],
        gap_type="improvable",
        capability="reasoning",
        why="Measured performance is below target.",
        expected_benefit="Improve reasoning quality.",
        risk=0.1,
        dependencies=[],
        files=[
            "backend/app/intelligence/example.py",
        ],
        implementation_plan=[
            "Inspect the affected capability.",
            "Implement the minimal improvement.",
        ],
        test_plan=[
            "Run regression tests.",
        ],
        rollback_plan=[
            "Restore previous implementation.",
        ],
    )

    decision = development_approval_gate.evaluate(
        task,
    )

    assert decision.approved is True

    autonomous_task = (
        development_task_adapter.to_autonomous_task(
            task=task,
            working_directory="C:/Projects/QIP",
            source_code="example source",
            target_path="backend/app/intelligence/example.py",
            test_command="python -m pytest -q",
        )
    )

    assert isinstance(
        autonomous_task,
        AutonomousTask,
    )

    assert autonomous_task.target_path == (
        "backend/app/intelligence/example.py"
    )

    assert autonomous_task.diagnosis["capability"] == (
        "reasoning"
    )

    assert autonomous_task.diagnosis["implementation_plan"] == [
        "Inspect the affected capability.",
        "Implement the minimal improvement.",
    ]

    assert autonomous_task.diagnosis["test_plan"] == [
        "Run regression tests.",
    ]

    assert autonomous_task.diagnosis["rollback_plan"] == [
        "Restore previous implementation.",
    ]
def test_proposed_development_task_cannot_enter_autonomous_pipeline():

    import pytest

    from backend.app.intelligence.development_planner import (
        DevelopmentTask,
    )
    from backend.app.intelligence.development_approval_gate import (
        development_approval_gate,
    )
    from backend.app.intelligence.development_task_adapter import (
        development_task_adapter,
    )

    task = DevelopmentTask(
        title="Unsafe autonomous change",
        objective="Attempt execution without approval.",
        priority=0.9,
        status="proposed",
        evidence=[
            "chapter8: approval_required",
        ],
        gap_type="improvable",
        capability="reasoning",
        why="Testing approval boundary.",
        expected_benefit="Should never execute without approval.",
        risk=0.5,
        dependencies=[],
        files=[],
        implementation_plan=[
            "Attempt autonomous execution.",
        ],
        test_plan=[
            "Verify that execution is blocked.",
        ],
        rollback_plan=[
            "Restore previous implementation.",
        ],
    )

    decision = development_approval_gate.evaluate(
        task,
    )

    assert decision.approved is False
    assert decision.status == "pending"

    with pytest.raises(ValueError):
        development_task_adapter.to_autonomous_task(
            task=task,
            working_directory="C:/Projects/QIP",
            source_code="unsafe source",
            target_path="backend/app/intelligence/example.py",
            test_command="python -m pytest -q",
        )
def test_rejected_development_task_cannot_enter_autonomous_pipeline():

    import pytest

    from backend.app.intelligence.development_planner import (
        DevelopmentTask,
    )
    from backend.app.intelligence.development_approval_gate import (
        development_approval_gate,
    )
    from backend.app.intelligence.development_task_adapter import (
        development_task_adapter,
    )

    task = DevelopmentTask(
        title="Rejected improvement",
        objective="This change must not execute.",
        priority=0.7,
        status="rejected",
        evidence=[
            "chapter8: rejected_task",
        ],
        gap_type="improvable",
        capability="reasoning",
        why="Testing rejection boundary.",
        expected_benefit="No autonomous execution.",
        risk=0.2,
        dependencies=[],
        files=[],
        implementation_plan=[
            "Attempt implementation.",
        ],
        test_plan=[
            "Verify rejection.",
        ],
        rollback_plan=[
            "Restore previous state.",
        ],
    )

    decision = development_approval_gate.evaluate(
        task,
    )

    assert decision.approved is False
    assert decision.status == "rejected"

    with pytest.raises(ValueError):
        development_task_adapter.to_autonomous_task(
            task=task,
            working_directory="C:/Projects/QIP",
            source_code="rejected source",
            target_path="backend/app/intelligence/example.py",
            test_command="python -m pytest -q",
        )
