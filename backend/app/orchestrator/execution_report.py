from dataclasses import dataclass, field
from typing import Any

from backend.app.providers.provider_response import ProviderResponse
from backend.app.providers.evaluation_result import EvaluationResult
from backend.app.providers.judge_result import JudgeResult
from backend.app.providers.evidence._result import EvidenceResult


@dataclass(slots=True)
class ExecutionReport:
    """
    Unified execution report produced by QIP.

    This object is the single output of the
    orchestration pipeline.
    """

    # General

    status: str

    response: str

    provider: str

    confidence: float

    # Planning

    agent: str | None = None

    execution_plan: Any | None = None

    # Runtime

    providers_used: int = 0

    successful_providers: int = 0

    # Analysis

    reasoning: list[str] = field(
        default_factory=list,
    )

    warnings: list[str] = field(
        default_factory=list,
    )

    disagreements: list[str] = field(
        default_factory=list,
    )

    evaluations: list[EvaluationResult] = field(
        default_factory=list,
    )

    judge_results: list[JudgeResult] = field(
        default_factory=list,
    )

    evidence: list[EvidenceResult] = field(
    default_factory=list,
)

# Provider data

    provider_responses: list[ProviderResponse] = field(
        default_factory=list,
    )

    # Tools

    tool_results: dict = field(
        default_factory=dict,
    )

    # Additional metadata

    metadata: dict[str, Any] = field(
        default_factory=dict,
    )

