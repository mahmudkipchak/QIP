import re

from backend.app.providers.evidence._result import (
    EvidenceResult,
)

from backend.app.providers.evidence._verifier import (
    evidence_verifier,
)


class EvidenceEngine:
    """
    Deterministic evidence orchestration layer.

    Extracts candidate claims from response text
    and passes explicitly supplied evidence to
    EvidenceVerifier.

    Provider confidence is never treated as
    factual evidence.
    """

    def extract_claims(
        self,
        text: str,
    ) -> list[str]:

        normalized = text.strip()

        if not normalized:
            return []

        sentences = re.split(
            r"(?<=[.!?])\s+",
            normalized,
        )

        claims: list[str] = []

        for sentence in sentences:

            claim = sentence.strip()

            if not claim:
                continue

            if claim in claims:
                continue

            claims.append(claim)

        return claims

    def verify_claims(
        self,
        text: str,
        evidence_by_claim: dict[str, list[str]] | None = None,
    ) -> list[EvidenceResult]:

        claims = self.extract_claims(text)

        if not claims:
            return []

        supplied = (
            evidence_by_claim
            if evidence_by_claim is not None
            else {}
        )

        results: list[EvidenceResult] = []

        for claim in claims:

            evidence = supplied.get(
                claim,
                [],
            )

            result = evidence_verifier.verify(
                claim=claim,
                evidence=evidence,
            )

            results.append(result)

        return results


evidence_engine = EvidenceEngine()
