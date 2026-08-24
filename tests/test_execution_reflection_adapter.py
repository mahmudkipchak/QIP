def test_verified_execution_can_be_reflected():

    from backend.app.intelligence.execution_reflection_adapter import (
        execution_reflection_adapter,
    )
    from backend.app.intelligence.autonomous_runner import (
        AutonomousRunResult,
    )
    from backend.app.intelligence.self_improvement_engine import (
        RepairResult,
    )

    repair = RepairResult(
        success=True,
        status="repaired",
        attempts=1,
        tests_output="10 passed in 0.42s",
        error=None,
        patch="valid patch",
    )

    result = AutonomousRunResult(
        success=True,
        status="completed",
        attempts=1,
        error=None,
        repair=repair,
    )

    report = execution_reflection_adapter.build_report(
        result=result,
    )

    assert report.status == "success"
    assert report.response == "10 passed in 0.42s"
    assert report.provider == "autonomous"
    assert report.confidence == 1.0
    assert report.providers_used == 1
    assert report.successful_providers == 1
    assert report.metadata["autonomous"] is True
    assert report.metadata["attempts"] == 1
    assert report.metadata["repair_status"] == "repaired"
    assert report.metadata["patch"] == "valid patch"
def test_execution_report_enters_reflection_engine():

    from backend.app.intelligence.execution_reflection_adapter import (
        execution_reflection_adapter,
    )
    from backend.app.intelligence.reflection_engine import (
        reflection_engine,
    )
    from backend.app.intelligence.autonomous_runner import (
        AutonomousRunResult,
    )
    from backend.app.intelligence.self_improvement_engine import (
        RepairResult,
    )

    repair = RepairResult(
        success=True,
        status="repaired",
        attempts=1,
        tests_output="10 passed in 0.42s",
        error=None,
        patch="valid patch",
    )

    result = AutonomousRunResult(
        success=True,
        status="completed",
        attempts=1,
        error=None,
        repair=repair,
    )

    report = execution_reflection_adapter.build_report(
        result=result,
    )

    reflection = reflection_engine.reflect(
        report=report,
    )

    assert reflection.success is True
    assert isinstance(
        reflection.reflections,
        list,
    )
    assert isinstance(
        reflection.weaknesses,
        list,
    )
    assert isinstance(
        reflection.improvements,
        list,
    )
    assert isinstance(
        reflection.discoveries,
        list,
    )

def test_reflection_result_enters_memory_bridge():

    from backend.app.intelligence.execution_reflection_adapter import (
        execution_reflection_adapter,
    )
    from backend.app.intelligence.reflection_engine import (
        reflection_engine,
    )
    from backend.app.intelligence.reflection_memory_bridge import (
        reflection_memory_bridge,
    )
    from backend.app.intelligence.autonomous_runner import (
        AutonomousRunResult,
    )
    from backend.app.intelligence.self_improvement_engine import (
        RepairResult,
    )

    repair = RepairResult(
        success=True,
        status="repaired",
        attempts=1,
        tests_output="10 passed in 0.42s",
        error=None,
        patch="valid patch",
    )

    result = AutonomousRunResult(
        success=True,
        status="completed",
        attempts=1,
        error=None,
        repair=repair,
    )

    report = execution_reflection_adapter.build_report(
        result=result,
    )

    reflection = reflection_engine.reflect(
        report=report,
    )

    saved = reflection_memory_bridge.process(
        reflection,
    )

    assert reflection.success is True
    assert saved >= 0
def test_reflection_weakness_is_persisted_to_memory():

    from backend.app.intelligence.reflection_engine import (
        reflection_engine,
    )
    from backend.app.intelligence.reflection_memory_bridge import (
        reflection_memory_bridge,
    )
    from backend.app.orchestrator.execution_report import (
        ExecutionReport,
    )

    report = ExecutionReport(
        status="failed",
        response="Execution failed.",
        provider="autonomous",
        confidence=0.2,
        providers_used=1,
        successful_providers=0,
    )

    reflection = reflection_engine.reflect(
        report=report,
    )

    assert reflection.success is True
    assert len(reflection.weaknesses) >= 1

    saved = reflection_memory_bridge.process(
        reflection,
    )

    assert saved >= 1
def test_reflection_weakness_is_actually_persisted():

    from backend.app.intelligence.reflection_engine import (
        reflection_engine,
    )
    from backend.app.intelligence.reflection_memory_bridge import (
        reflection_memory_bridge,
    )
    from backend.app.memory.brain_memory_store import (
        brain_memory_store,
    )
    from backend.app.orchestrator.execution_report import (
        ExecutionReport,
    )

    report = ExecutionReport(
        status="failed",
        response="Execution failed.",
        provider="autonomous",
        confidence=0.2,
        providers_used=1,
        successful_providers=0,
    )

    reflection = reflection_engine.reflect(
        report=report,
    )

    assert reflection.success is True
    assert reflection.weaknesses

    saved = reflection_memory_bridge.process(
        reflection,
    )

    assert saved >= 1

    memories = brain_memory_store.list_recent(
        memory_type="weakness",
        limit=20,
    )

    assert memories

    matching = [
        memory
        for memory in memories
        if memory.content in reflection.weaknesses
    ]

    assert matching

    memory = matching[0]

    assert memory.memory_type == "weakness"
    assert memory.source == "reflection_engine"
    assert memory.source_type == "internal"
    assert memory.confidence == 0.9
    assert memory.importance == 0.9
def test_autonomous_execution_completes_full_reflection_memory_cycle():

    from backend.app.intelligence.execution_verifier import (
        execution_verifier,
    )
    from backend.app.intelligence.execution_reflection_adapter import (
        execution_reflection_adapter,
    )
    from backend.app.intelligence.reflection_engine import (
        reflection_engine,
    )
    from backend.app.intelligence.reflection_memory_bridge import (
        reflection_memory_bridge,
    )
    from backend.app.intelligence.autonomous_runner import (
        AutonomousRunResult,
    )
    from backend.app.intelligence.self_improvement_engine import (
        RepairResult,
    )
    from backend.app.memory.brain_memory_store import (
        brain_memory_store,
    )

    repair = RepairResult(
        success=True,
        status="repaired",
        attempts=1,
        tests_output="15 passed in 0.31s",
        error=None,
        patch="valid autonomous patch",
    )

    result = AutonomousRunResult(
        success=True,
        status="completed",
        attempts=1,
        error=None,
        repair=repair,
    )

    verification = execution_verifier.verify(
        result=result,
    )

    assert verification.success is True
    assert verification.verified is True
    assert verification.status == "verified"

    report = execution_reflection_adapter.build_report(
        result=result,
    )

    assert report.status == "success"

    reflection = reflection_engine.reflect(
        report=report,
    )

    assert reflection.success is True

    saved = reflection_memory_bridge.process(
        reflection,
    )

    assert saved >= 0

    recent = brain_memory_store.list_recent(
        limit=20,
    )

    assert isinstance(recent, list)

def test_reflection_memory_can_feed_development_planner():

    from backend.app.memory.brain_memory_store import (
        brain_memory_store,
    )
    from backend.app.intelligence.improvement_analyzer import (
        improvement_analyzer,
    )
    from backend.app.intelligence.development_planner import (
        development_planner,
    )

    memory_id = brain_memory_store.save(
        memory_type="weakness",
        title="Autonomous cycle weakness",
        content=(
            "Autonomous verification should improve "
            "failure detection."
        ),
        source="chapter8_test",
        source_type="internal",
        confidence=0.95,
        importance=0.9,
    )

    analysis = improvement_analyzer.analyze(
        limit=50,
    )

    assert analysis.success is True

    matching = [
        candidate
        for candidate in analysis.candidates
        if candidate.reason
        == "Autonomous verification should improve "
           "failure detection."
    ]

    assert matching

    plan = development_planner.build(
        limit=10,
    )

    assert plan.success is True

    tasks = [
        task
        for task in plan.tasks
        if task.objective
        == "Autonomous verification should improve "
           "failure detection."
    ]

    assert tasks

    task = tasks[0]

    assert task.status == "proposed"
    assert task.priority > 0.0
    assert any(
        f"memory_id={memory_id}" in evidence
        for evidence in task.evidence
    )

