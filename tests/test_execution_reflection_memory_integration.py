def test_verified_execution_reflection_reaches_memory_bridge():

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


    class FakeReflectionEngine:

        def __init__(self):
            self.received_report = None

        def reflect(self, report=None, consensus=None):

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
                        title="Autonomous execution observed",
                        content="Verified autonomous execution completed.",
                        confidence=1.0,
                        importance=0.8,
                    )
                ],
            )


    class FakeMemoryBridge:

        def __init__(self):
            self.received_result = None

        def process(self, result):

            self.received_result = result
            return len(result.reflections)


    repair = RepairResult(
        success=True,
        status="repaired",
        attempts=1,
        tests_output="10 passed in 0.42s",
        error=None,
        patch="valid patch",
    )

    run_result = AutonomousRunResult(
        success=True,
        status="completed",
        attempts=1,
        error=None,
        repair=repair,
    )

    verification = execution_verifier.verify(
        result=run_result,
    )

    assert verification.success is True
    assert verification.verified is True

    report = execution_reflection_adapter.build_report(
        result=run_result,
    )

    assert report.status == "success"

    reflection_engine = FakeReflectionEngine()
    memory_bridge = FakeMemoryBridge()

    service = ExecutionReflectionService()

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

    assert saved == 1

    assert reflection_engine.received_report is report

    assert (
        memory_bridge.received_result is not None
    )

    assert (
        memory_bridge.received_result.success
        is True
    )

    assert len(
        memory_bridge.received_result.reflections
    ) == 1
