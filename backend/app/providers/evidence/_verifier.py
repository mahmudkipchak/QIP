from backend.app.providers.evidence._result import (
    EvidenceResult,
)


class EvidenceVerifier:
    """
    Deterministic evidence verification layer.

    This component does not fetch external sources.
    It classifies explicitly supplied evidence.

    It must not confuse provider confidence
    with factual verification.
    """

    def verify(
        self,
        claim: str,
        evidence: list[str] | None = None,
        *,
        sufficient: bool = False,
        conflicting: bool = False,
        confidence: float = 0.0,
        reasoning: str = "",
    ) -> EvidenceResult:

        normalized_claim = claim.strip()

        if not normalized_claim:
            return EvidenceResult(
                claim="",
                status="INSUFFICIENT_EVIDENCE",
                confidence=0.0,
                evidence=[],
                reasoning="Claim is empty.",
            )

        supplied_evidence = [
            item.strip()
            for item in (evidence or [])
            if item and item.strip()
        ]

        if conflicting:
            status = "CONFLICTING"

        elif not supplied_evidence:
            status = "UNVERIFIED"

        elif not sufficient:
            status = "INSUFFICIENT_EVIDENCE"

        else:
            status = "VERIFIED"

        normalized_confidence = max(
            0.0,
            min(
                1.0,
                confidence,
            ),
        )

        return EvidenceResult(
            claim=normalized_claim,
            status=status,
            confidence=round(
                normalized_confidence,
                3,
            ),
            evidence=supplied_evidence,
            reasoning=reasoning,
        )


evidence_verifier = EvidenceVerifier()
