from backend.app.providers.evidence._verifier import (
    evidence_verifier,
)


def test_empty_evidence_is_unverified():

    result = evidence_verifier.verify(
        "Python was created in 1991."
    )

    assert result.status == "UNVERIFIED"
    assert result.confidence == 0.0
    assert result.evidence == []


def test_insufficient_evidence_is_not_verified():

    result = evidence_verifier.verify(
        "Python was created in 1991.",
        evidence=["Some statement"],
        sufficient=False,
    )

    assert result.status == "INSUFFICIENT_EVIDENCE"


def test_sufficient_evidence_is_verified():

    result = evidence_verifier.verify(
        "Python was created in 1991.",
        evidence=[
            "Evidence source confirms the claim."
        ],
        sufficient=True,
        confidence=0.95,
    )

    assert result.status == "VERIFIED"
    assert result.confidence == 0.95
    assert len(result.evidence) == 1


def test_conflicting_evidence_overrides_sufficiency():

    result = evidence_verifier.verify(
        "Python was created in 1991.",
        evidence=[
            "Source A says 1991.",
            "Source B says 2001.",
        ],
        sufficient=True,
        conflicting=True,
        confidence=0.5,
    )

    assert result.status == "CONFLICTING"
    assert result.confidence == 0.5
    assert len(result.evidence) == 2


def test_empty_claim_is_insufficient():

    result = evidence_verifier.verify(
        "",
        evidence=["Some evidence"],
        sufficient=True,
        confidence=1.0,
    )

    assert result.status == "INSUFFICIENT_EVIDENCE"
    assert result.confidence == 0.0
    assert result.claim == ""
