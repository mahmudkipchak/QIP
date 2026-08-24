from backend.app.providers.evidence._engine import (
    evidence_engine,
)


def test_extract_claims_from_single_sentence():

    result = evidence_engine.extract_claims(
        "Python is a programming language."
    )

    assert result == [
        "Python is a programming language."
    ]


def test_extract_claims_from_multiple_sentences():

    result = evidence_engine.extract_claims(
        "Python is a programming language. "
        "It is widely used for software development."
    )

    assert result == [
        "Python is a programming language.",
        "It is widely used for software development.",
    ]


def test_extract_claims_ignores_empty_text():

    assert (
        evidence_engine.extract_claims("")
        == []
    )


def test_verify_claims_without_evidence_is_unverified():

    result = evidence_engine.verify_claims(
        "Python is a programming language."
    )

    assert len(result) == 1

    assert result[0].claim == (
        "Python is a programming language."
    )

    assert result[0].status == "UNVERIFIED"

    assert result[0].confidence == 0.0

    assert result[0].evidence == []


def test_verify_claims_with_supplied_evidence():

    claim = "Python is a programming language."

    result = evidence_engine.verify_claims(
        claim,
        evidence_by_claim={
            claim: [
                "Supplied source confirms the claim."
            ]
        },
    )

    assert len(result) == 1

    assert result[0].status == "INSUFFICIENT_EVIDENCE"

    assert result[0].evidence == [
        "Supplied source confirms the claim."
    ]


def test_duplicate_claims_are_removed():

    result = evidence_engine.extract_claims(
        "Python is a programming language. "
        "Python is a programming language."
    )

    assert result == [
        "Python is a programming language."
    ]


