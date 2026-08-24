from dataclasses import dataclass, field


@dataclass(slots=True)
class DevelopmentAgentResult:
    success: bool
    status: str
    analysis: str = ""
    root_cause: str = ""
    proposed_changes: list[str] = field(
        default_factory=list,
    )
    test_plan: list[str] = field(
        default_factory=list,
    )
    confidence: float = 0.0
    evidence: list[str] = field(
        default_factory=list,
    )
    error: str | None = None


class DevelopmentAgentResultValidator:
    """
    Validates the structured result returned by a
    development agent.

    This layer does not execute or apply changes.
    """

    def validate(
        self,
        result: DevelopmentAgentResult,
    ) -> None:

        if not 0.0 <= result.confidence <= 1.0:
            raise ValueError(
                "confidence must be between 0 and 1."
            )

        if not result.success:
            return

        if not result.analysis.strip():
            raise ValueError(
                "Successful development result must "
                "contain analysis."
            )

        if not result.root_cause.strip():
            raise ValueError(
                "Successful development result must "
                "contain root cause."
            )

        if not result.proposed_changes:
            raise ValueError(
                "Successful development result must "
                "contain proposed changes."
            )

        if not result.test_plan:
            raise ValueError(
                "Successful development result must "
                "contain a test plan."
            )


development_agent_result_validator = (
    DevelopmentAgentResultValidator()
)
