def test_approved_development_task_flows_into_autonomous_queue():

    from backend.app.intelligence.development_planner import (
        DevelopmentTask,
    )
    from backend.app.intelligence.development_task_queue import (
        DevelopmentTaskQueue,
    )
    from backend.app.intelligence.development_task_adapter import (
        development_task_adapter,
    )
    from backend.app.intelligence.autonomous_task import (
        AutonomousTask,
    )
    from backend.app.intelligence.autonomous_task_queue import (
        AutonomousTaskQueue,
    )

    development_queue = DevelopmentTaskQueue()

    task = DevelopmentTask(
        title="Autonomous reasoning improvement",
        objective="Improve measured reasoning performance.",
        priority=0.8,
        status="approved",
        evidence=[
            "memory_id=chapter8-integration",
        ],
        gap_type="improvable",
        capability="reasoning",
        why="Measured reasoning performance requires improvement.",
        expected_benefit="Improve reasoning performance.",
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
            "Restore the previous implementation.",
        ],
    )

    development_queue.add(task)

    queued_development_task = (
        development_queue.get_next()
    )

    assert queued_development_task is task
    assert queued_development_task.status == "approved"

    autonomous_task = (
        development_task_adapter.to_autonomous_task(
            task=queued_development_task,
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

    autonomous_queue = AutonomousTaskQueue()

    autonomous_queue.add(
        autonomous_task,
    )

    assert autonomous_queue.empty is False
    assert autonomous_queue.size == 1

    queued_autonomous_task = (
        autonomous_queue.get_next()
    )

    assert queued_autonomous_task is autonomous_task
    assert autonomous_queue.empty is True
def test_approved_development_task_enters_development_queue():

    from backend.app.intelligence.development_planner import (
        DevelopmentTask,
    )
    from backend.app.intelligence.development_task_queue import (
        DevelopmentTaskQueue,
    )

    queue = DevelopmentTaskQueue()

    task = DevelopmentTask(
        title="Approved improvement",
        objective="Improve measured capability performance.",
        priority=0.8,
        status="approved",
        evidence=[
            "memory_id=chapter8-queue",
        ],
        gap_type="improvable",
        capability="reasoning",
        why="Measured performance requires improvement.",
        expected_benefit="Improve capability performance.",
        risk=0.1,
        dependencies=[],
        files=[],
        implementation_plan=[],
        test_plan=[],
        rollback_plan=[],
    )

    queue.add(task)

    assert queue.empty is False
    assert queue.size == 1

    queued = queue.get_next()

    assert queued is task
    assert queued.status == "approved"
    assert queue.empty is True
