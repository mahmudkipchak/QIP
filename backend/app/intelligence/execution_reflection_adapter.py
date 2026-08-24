from backend.app.intelligence.autonomous_runner import (
    AutonomousRunResult,
)

from backend.app.intelligence.execution_verifier import (
    execution_verifier,
)

from backend.app.orchestrator.execution_report import (
    ExecutionReport,
)


class ExecutionReflectionAdapter:
    """
    Converts a verified autonomous execution result into
    the existing ExecutionReport contract expected by
    the ReflectionEngine.

    Verification is mandatory before an autonomous result
    can become a successful reflection report.

    This layer does not execute code and does not modify
    source code.
    """

    def build_report(
        self,
        result: AutonomousRunResult,
    ) -> ExecutionReport:

        if not isinstance(
            result,
            AutonomousRunResult,
        ):
            raise TypeError(
                "result must be an AutonomousRunResult."
            )

        verification = execution_verifier.verify(
            result=result,
        )

        if not verification.verified:

            return ExecutionReport(
                status=verification.status,
                response=(
                    verification.error
                    or "Autonomous execution was not verified."
                ),
                provider="autonomous",
                confidence=0.0,
                providers_used=0,
                successful_providers=0,
                warnings=[
                    verification.error
                    or "Autonomous execution was not verified."
                ],
                metadata={
                    "autonomous": True,
                    "verified": False,
                },
            )

        repair = result.repair

        return ExecutionReport(
            status="success",
            response=(
                repair.tests_output
                if repair is not None
                else "Autonomous repair completed successfully."
            ),
            provider="autonomous",
            confidence=1.0,
            providers_used=1,
            successful_providers=1,
            metadata={
                "autonomous": True,
                "verified": True,
                "attempts": result.attempts,
                "repair_status": repair.status,
                "patch": repair.patch,
            },
        )


execution_reflection_adapter = ExecutionReflectionAdapter()
