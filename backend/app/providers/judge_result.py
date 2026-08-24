from dataclasses import dataclass


@dataclass(slots=True)
class JudgeResult:
    """
    Result produced by the AI Judge.
    """

    provider: str

    score: float

    factuality: float

    completeness: float

    consistency: float

    relevance: float

    reasoning: str = ""

    verified: bool = False