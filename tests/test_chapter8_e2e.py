def test_full_controlled_chapter8_autonomous_development_cycle():

    from backend.app.intelligence.development_planner import (
        DevelopmentTask,
    )
    from backend.app.intelligence.development_approval_gate import (
        development_approval_gate,
    )
    from backend.app.intelligence.development_task_queue import (
        DevelopmentTaskQueue,
    )
    from backend.app.intelligence.development_task_adapter import (
        development_task_adapter,
    )
    from backend.app.intelligence.autonomous_task_queue import (
        AutonomousTaskQueue,
    )
    from backend.app.intelligence.autonomous_supervisor import (
        AutonomousSupervisor,
    )
    from backend.app.intelligence.autonomous_loop import (
        AutonomousLoop,
    )
    from backend.app.intelligence.autonomous_runner import (
        AutonomousRunResult,
    )
    from backend.app.intelligence.self_improvement_engine import (
        RepairResult,
    )
    from backend.app.intelligence.execution_verifier import (
        execution_verifier,
    )
    from backend.app.intelligence.execution_reflection_adapter import (
        execution_reflection_adapter,
    )
    from backend.app.intelligence.execution_reflection_service import (
        ExecutionReflectionService,
    )


    # ---------------------------------------------------------
    # 1. DEVELOPMENT TASK
    # ---------------------------------------------------------

    task = DevelopmentTask(
        title="Improve reasoning",
        objective="Improve measured reasoning performance.",
        priority=0.9,
        status="proposed",
        evidence=[
            "memory_id=chapter8-e2e",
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


    # ---------------------------------------------------------
    # 2. HUMAN APPROVAL BOUNDARY
    # ---------------------------------------------------------

    decision = development_approval_gate.evaluate(
        task,
    )

    assert decision.approved is False
    assert decision.status == "pending"

    task.status = "approved"

    decision = development_approval_gate.evaluate(
        task,
    )

    assert decision.approved is True
    assert decision.status == "approved"


    # ---------------------------------------------------------
    # 3. DEVELOPMENT QUEUE
    # ---------------------------------------------------------

    development_queue = DevelopmentTaskQueue()

    development_queue.add(task)

    queued_task = development_queue.get_next()

    assert queued_task is task
    assert queued_task.status == "approved"


    # ---------------------------------------------------------
    # 4. DEVELOPMENT TASK → AUTONOMOUS TASK
    # ---------------------------------------------------------

    autonomous_task = (
        development_task_adapter.to_autonomous_task(
            task=queued_task,
            working_directory="C:/Projects/QIP",
            source_code="controlled source",
            target_path="backend/app/intelligence/example.py",
            test_command="python -m pytest -q",
        )
    )

    autonomous_queue = AutonomousTaskQueue()

    autonomous_queue.add(
        autonomous_task,
    )

    assert autonomous_queue.size == 1


    # ---------------------------------------------------------
    # 5. CONTROLLED AUTONOMOUS RUNNER
    # ---------------------------------------------------------

    repair = RepairResult(
        success=True,
        status="repaired",
        attempts=1,
        tests_output="15 passed in 0.31s",
        error=None,
        patch="controlled patch",
    )

    expected_run_result = AutonomousRunResult(
        success=True,
        status="completed",
        attempts=1,
        error=None,
        repair=repair,
    )


    class ControlledRunner:

        def __init__(self):
            self.received_task = None

        def run(
            self,
            task,
            provider_name="lmstudio",
        ):
            self.received_task = task
            return expected_run_result


    runner = ControlledRunner()

    loop = AutonomousLoop(
        runner=runner,
    )

    supervisor = AutonomousSupervisor(
        loop=loop,
    )


    # ---------------------------------------------------------
    # 6. AUTONOMOUS SUPERVISOR
    # ---------------------------------------------------------

    supervisor_result = supervisor.run(
        queue=autonomous_queue,
        provider_name="lmstudio",
    )

    assert supervisor_result.success is True
    assert supervisor_result.status == "completed"
    assert supervisor_result.tasks_completed == 1
    assert supervisor_result.tasks_failed == 0

    assert runner.received_task is autonomous_task


    # ---------------------------------------------------------
    # 7. VERIFICATION
    # ---------------------------------------------------------

    verification = execution_verifier.verify(
        result=expected_run_result,
    )

    assert verification.success is True
    assert verification.verified is True
    assert verification.status == "verified"


    # ---------------------------------------------------------
    # 8. REFLECTION ADAPTER
    # ---------------------------------------------------------

    report = execution_reflection_adapter.build_report(
        result=expected_run_result,
    )

    assert report.status == "success"
    assert report.metadata["verified"] is True


    # ---------------------------------------------------------
    # 9. REFLECTION → MEMORY BRIDGE
    # ---------------------------------------------------------

    class FakeReflectionEngine:

        def __init__(self):
            self.received_report = None

        def reflect(
            self,
            report=None,
            consensus=None,
        ):

            self.received_report = report

            from backend.app.intelligence.reflection_engine import (
                ReflectionResult,
                Reflection,
            )

            return ReflectionResult(
                success=True,
                reflections=[
                    Reflection(
                        category="observation",
                        title="Chapter 8 cycle completed",
                        content=(
                            "Controlled autonomous development "
                            "cycle completed and verified."
                        ),
                        confidence=1.0,
                        importance=0.9,
                    )
                ],
            )


    class FakeMemoryBridge:

        def __init__(self):
            self.received_result = None

        def process(self, result):
            self.received_result = result
            return len(result.reflections)


    reflection_engine = FakeReflectionEngine()
    memory_bridge = FakeMemoryBridge()

    service_module = __import__(
        "backend.app.intelligence.execution_reflection_service",
        fromlist=[
            "reflection_engine",
            "reflection_memory_bridge",
        ],
    )

    original_engine = service_module.reflection_engine
    original_bridge = service_module.reflection_memory_bridge

    try:

        service_module.reflection_engine = (
            reflection_engine
        )

        service_module.reflection_memory_bridge = (
            memory_bridge
        )

        service = ExecutionReflectionService()

        saved = service.process(
            report,
        )

    finally:

        service_module.reflection_engine = (
            original_engine
        )

        service_module.reflection_memory_bridge = (
            original_bridge
        )


    # ---------------------------------------------------------
    # 10. FINAL ASSERTIONS
    # ---------------------------------------------------------

    assert saved == 1

    assert (
        reflection_engine.received_report
        is report
    )

    assert (
        memory_bridge.received_result
        is not None
    )

    assert (
        memory_bridge.received_result.success
        is True
    )

    assert len(
        memory_bridge.received_result.reflections
    ) == 1

