from dataclasses import dataclass, field


@dataclass
class IntelligenceResult:
    """
    Result of Intelligence analysis.
    """

    execution_plan: object | None = None

    confidence: float = 0.0

    reasoning: list[str] = field(default_factory=list)

    warnings: list[str] = field(default_factory=list)