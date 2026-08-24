from dataclasses import dataclass, field


@dataclass(slots=True)
class EvidenceResult:
    """
    Verification result for a single factual claim.

    status:
        VERIFIED
        UNVERIFIED
        CONFLICTING
        INSUFFICIENT_EVIDENCE
    """

    claim: str

    status: str

    confidence: float

    evidence: list[str] = field(
        default_factory=list,
    )

    reasoning: str = ""
