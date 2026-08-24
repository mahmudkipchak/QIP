def test_unverified_autonomous_result_cannot_become_successful_reflection_report():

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

    repair = RepairResult(
        success=True,
        status="repaired",
        attempts=1,
        tests_output="Everything looks good.",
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

    verification = execution_verifier.verify(
        result=result,
    )

    assert verification.success is True
    assert verification.verified is False

    report = execution_reflection_adapter.build_report(
        result=result,
    )

    assert report.status != "success"
