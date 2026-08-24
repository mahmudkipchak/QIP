from backend.app.intelligence.autonomous_runner import (
    AutonomousRunResult,
)


def test_execution_verification_accepts_successful_run():

    from backend.app.intelligence.execution_verifier import (
        execution_verifier,
    )
    from backend.app.intelligence.self_improvement_engine import (
        RepairResult,
    )

    repair = RepairResult(
        success=True,
        status="repaired",
        attempts=1,
        tests_output="4 passed",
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
    assert verification.verified is True
    assert verification.status == "verified"


def test_execution_verification_rejects_failed_run():

    from backend.app.intelligence.execution_verifier import (
        execution_verifier,
    )

    result = AutonomousRunResult(
        success=False,
        status="failed",
        attempts=1,
        error="Tests failed.",
        repair=None,
    )

    verification = execution_verifier.verify(
        result=result,
    )

    assert verification.success is True
    assert verification.verified is False
    assert verification.status == "failed"


def test_execution_verification_rejects_restricted_run():

    from backend.app.intelligence.execution_verifier import (
        execution_verifier,
    )

    result = AutonomousRunResult(
        success=False,
        status="restricted",
        error="Autonomous execution is restricted.",
        repair=None,
    )

    verification = execution_verifier.verify(
        result=result,
    )

    assert verification.success is True
    assert verification.verified is False
    assert verification.status == "restricted"


def test_execution_verification_requires_repair_result_for_success():

    from backend.app.intelligence.execution_verifier import (
        execution_verifier,
    )

    result = AutonomousRunResult(
        success=True,
        status="completed",
        attempts=1,
        error=None,
        repair=None,
    )

    verification = execution_verifier.verify(
        result=result,
    )

    assert verification.success is True
    assert verification.verified is False
    assert verification.status == "unverified"


def test_execution_verification_requires_repair_success():

    from backend.app.intelligence.execution_verifier import (
        execution_verifier,
    )
    from backend.app.intelligence.self_improvement_engine import (
        RepairResult,
    )

    repair = RepairResult(
        success=False,
        status="max_attempts",
        attempts=3,
        tests_output="Tests failed.",
        error="Regression tests failed.",
        patch=None,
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
    assert verification.status == "unverified"


def test_execution_verification_requires_passing_tests():

    from backend.app.intelligence.execution_verifier import (
        execution_verifier,
    )
    from backend.app.intelligence.self_improvement_engine import (
        RepairResult,
    )

    repair = RepairResult(
        success=True,
        status="repaired",
        attempts=1,
        tests_output="",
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
    assert verification.status == "unverified"

def test_execution_verification_rejects_non_test_output():

    from backend.app.intelligence.execution_verifier import (
        execution_verifier,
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
    assert verification.status == "unverified"


def test_execution_verification_accepts_pytest_success_output():

    from backend.app.intelligence.execution_verifier import (
        execution_verifier,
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
        tests_output="12 passed in 0.42s",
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
    assert verification.verified is True
    assert verification.status == "verified"

def test_execution_verification_rejects_mixed_pytest_failure():

    from backend.app.intelligence.execution_verifier import (
        execution_verifier,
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
        tests_output="11 failed, 12 passed in 0.84s",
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
    assert verification.status == "unverified"

def test_execution_verification_rejects_success_with_error():

    from backend.app.intelligence.execution_verifier import (
        execution_verifier,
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
        tests_output="12 passed in 0.42s",
        error="Unexpected repair error.",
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
    assert verification.status == "unverified"

