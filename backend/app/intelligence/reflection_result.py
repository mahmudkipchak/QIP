from dataclasses import dataclass, field


@dataclass(slots=True)
class ReflectionCandidate:
    """
    A candidate insight produced by QIP self-reflection.

    Reflection does not automatically become permanent memory.
    A later memory gate decides whether the candidate is worthy
    of persistence.
    """

    memory_type: str

    title: str

    content: str

    confidence: float = 0.5

    importance: float = 0.5

    source: str | None = None

    source_type: str = "execution"

    evidence: list[str] = field(
        default_factory=list,
    )


@dataclass(slots=True)
class ReflectionResult:
    """
    Structured result of one self-reflection cycle.
    """

    candidates: list[ReflectionCandidate] = field(
        default_factory=list,
    )

    summary: str = ""

    success: bool = True

    error: str | None = None
