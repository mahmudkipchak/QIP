from dataclasses import dataclass

from backend.app.intelligence.autonomous_runner import (
    AutonomousRunResult,
)


@dataclass(slots=True)
class ExecutionVerificationResult:
    success: bool
    verified: bool
    status: str
    error: str | None = None


class ExecutionVerifier:
    """
    Verifies the outcome of an autonomous execution.

    This layer does not execute code and does not modify source code.
    It only evaluates the AutonomousRunResult produced by the runner.
    """

    def verify(
        self,
        result: AutonomousRunResult,
    ) -> ExecutionVerificationResult:

        if not isinstance(
            result,
            AutonomousRunResult,
        ):
            raise TypeError(
                "result must be an AutonomousRunResult."
            )

        if not result.success:

            return ExecutionVerificationResult(
                success=True,
                verified=False,
                status=result.status,
                error=result.error,
            )

        repair = result.repair

        if repair is None:

            return ExecutionVerificationResult(
                success=True,
                verified=False,
                status="unverified",
                error=(
                    "Successful execution has no "
                    "repair result to verify."
                ),
            )

        if not repair.success:

            return ExecutionVerificationResult(
                success=True,
                verified=False,
                status="unverified",
                error=(
                    "Repair result reports unsuccessful "
                    "execution."
                ),
            )

        if repair.error:

            return ExecutionVerificationResult(
                success=True,
                verified=False,
                status="unverified",
                error=(
                    "Repair result contains an error: "
                    f"{repair.error}"
                ),
            )

        if not repair.tests_output.strip():

            return ExecutionVerificationResult(
                success=True,
                verified=False,
                status="unverified",
                error=(
                    "Successful repair has no test output "
                    "confirming verification."
                ),
            )

        test_output = repair.tests_output.lower()

        if "failed" in test_output:

            return ExecutionVerificationResult(
                success=True,
                verified=False,
                status="unverified",
                error=(
                    "Test output contains failed tests."
                ),
            )

        if "passed" not in test_output:

            return ExecutionVerificationResult(
                success=True,
                verified=False,
                status="unverified",
                error=(
                    "Test output does not contain evidence "
                    "of successful tests."
                ),
            )

        if repair.patch is None:

            return ExecutionVerificationResult(
                success=True,
                verified=False,
                status="unverified",
                error=(
                    "Successful repair has no patch "
                    "result to verify."
                ),
            )

        return ExecutionVerificationResult(
            success=True,
            verified=True,
            status="verified",
        )


execution_verifier = ExecutionVerifier()
