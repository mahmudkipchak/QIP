from backend.app.providers.evidence._result import (
    EvidenceResult,
)


def test_evidence_result_defaults():

    result = EvidenceResult(
        claim="Python was created in 1991.",
        status="UNVERIFIED",
        confidence=0.0,
    )

    assert result.claim == (
        "Python was created in 1991."
    )

    assert result.status == "UNVERIFIED"
    assert result.confidence == 0.0
    assert result.evidence == []
    assert result.reasoning == ""


def test_evidence_result_accepts_evidence():

    result = EvidenceResult(
        claim="Python was created in 1991.",
        status="VERIFIED",
        confidence=0.95,
        evidence=[
            "Evidence item 1",
            "Evidence item 2",
        ],
        reasoning="Claim supported.",
    )

    assert result.status == "VERIFIED"
    assert result.confidence == 0.95
    assert len(result.evidence) == 2
    assert result.reasoning == "Claim supported."


def test_evidence_result_supports_conflicting_status():

    result = EvidenceResult(
        claim="Python was created in 1991.",
        status="CONFLICTING",
        confidence=0.5,
        evidence=[
            "Provider A: 1991",
            "Provider B: 2001",
        ],
    )

    assert result.status == "CONFLICTING"
    assert len(result.evidence) == 2
