from dataclasses import dataclass


@dataclass(slots=True)
class EvaluationResult:
    """
    Quality evaluation of one provider response.

    All metric values are normalized to the range 0..1.

    factuality
        Base factuality signal supplied by the provider.
        Full factual verification belongs to the verification layer.

    completeness
        Heuristic estimate of how sufficiently the response
        addresses the requested task.

    consistency
        Internal consistency signal for the response.

    latency_score
        Normalized latency quality signal.

    relevance
        Estimate of how directly the response addresses
        the requested task.
        Defaults to 0.0 for backward compatibility with
        existing callers that do not provide this metric.

    reasoning
        Human-readable explanation of the evaluation.
    """

    provider: str

    score: float

    confidence: float

    factuality: float

    completeness: float

    consistency: float

    latency_score: float

    relevance: float = 0.0

    reasoning: str = ""
