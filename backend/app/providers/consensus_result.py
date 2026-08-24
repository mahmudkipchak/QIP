from dataclasses import dataclass, field

from backend.app.providers.evaluation_result import EvaluationResult
from backend.app.providers.judge_result import JudgeResult
from backend.app.providers.comparison_result import ComparisonResult
from backend.app.providers.evidence._result import EvidenceResult


@dataclass(slots=True)
class ConsensusResult:
    """
    Final consensus generated from all providers.
    """

    answer: str

    confidence: float

    winner: str

    disagreements: list[str]

    evaluations: list[EvaluationResult]

    providers_used: int = 0

    successful_providers: int = 0

    judge_results: list[JudgeResult] = field(
        default_factory=list,
    )

    comparisons: list[ComparisonResult] = field(
        default_factory=list,
    )

    evidence: list[EvidenceResult] = field(
        default_factory=list,
    )

