
from backend.app.providers.response_verifier import (
    response_verifier,
)

from backend.app.providers.consensus_result import (
    ConsensusResult,
)


def make_consensus(
    answer,
    successful_providers=1,
):

    return ConsensusResult(
        answer=answer,
        confidence=0.8,
        winner="test_provider",
        disagreements=[],
        evaluations=[],
        providers_used=1,
        successful_providers=successful_providers,
    )


def test_verifier_keeps_normal_answer():

    consensus = make_consensus(
        "Python is a programming language."
    )

    result = response_verifier.verify(
        consensus
    )

    assert result.answer == (
        "Python is a programming language."
    )

    assert result.disagreements == []


def test_verifier_replaces_empty_answer():

    consensus = make_consensus("")

    result = response_verifier.verify(
        consensus
    )

    assert result.answer == (
        "No valid response was produced."
    )


def test_verifier_marks_all_providers_failed():

    consensus = make_consensus(
        "No response",
        successful_providers=0,
    )

    result = response_verifier.verify(
        consensus
    )

    assert (
        "All providers failed."
        in result.disagreements
    )


def test_verifier_marks_short_answer():

    consensus = make_consensus(
        "Short"
    )

    result = response_verifier.verify(
        consensus
    )

    assert (
        "Answer is unusually short."
        in result.disagreements
    )


def test_verifier_does_not_modify_long_answer():

    answer = (
        "Python is a programming language "
        "used for software development."
    )

    consensus = make_consensus(answer)

    result = response_verifier.verify(
        consensus
    )

    assert result.answer == answer
    assert (
        "Answer is unusually short."
        not in result.disagreements
    )
