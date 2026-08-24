from backend.app.providers.consensus_engine import consensus_engine
from backend.app.providers.provider_response import ProviderResponse


def make_response(
    provider,
    text,
    confidence=1.0,
    latency=1.0,
    success=True,
    error=None,
):
    return ProviderResponse(
        provider=provider,
        model="test-model",
        text=text,
        success=success,
        latency=latency,
        confidence=confidence,
        error=error,
    )


def test_consensus_selects_good_provider():

    responses = [
        make_response(
            "good",
            (
                "Python is a high-level programming "
                "language used for software development."
            ),
        ),
        make_response(
            "weak",
            "yes",
            confidence=1.0,
        ),
    ]

    result = consensus_engine.build(
        responses,
        task_type="knowledge",
    )

    assert result.answer
    assert result.winner == "good"
    assert result.successful_providers == 2
    assert result.judge_results


def test_consensus_rejects_minimal_provider():

    responses = [
        make_response(
            "bad",
            "yes",
            confidence=1.0,
        ),
        make_response(
            "good",
            (
                "Python is a programming language "
                "used for software development."
            ),
            confidence=1.0,
        ),
    ]

    result = consensus_engine.build(
        responses,
        task_type="knowledge",
    )

    assert result.winner == "good"

    bad_judge = next(
        item
        for item in result.judge_results
        if item.provider == "bad"
    )

    assert bad_judge.verified is False


def test_consensus_handles_all_rejected_responses():

    responses = [
        make_response(
            "provider_a",
            "yes",
            confidence=1.0,
        ),
        make_response(
            "provider_b",
            "no",
            confidence=1.0,
        ),
    ]

    result = consensus_engine.build(
        responses,
        task_type="knowledge",
    )

    assert result.answer
    assert result.judge_results
    assert all(
        item.verified is False
        for item in result.judge_results
    )


def test_consensus_passes_code_task_type():

    response = make_response(
        "code_provider",
        (
            "def add(a, b):\n"
            "    return a + b"
        ),
    )

    result = consensus_engine.build(
        [response],
        task_type="code",
    )

    assert result.evaluations
    assert result.judge_results

    assert (
        "code"
        in result.evaluations[0].reasoning
    )

    assert (
        "code"
        in result.judge_results[0].reasoning
    )


def test_consensus_detects_disagreement():

    responses = [
        make_response(
            "provider_a",
            (
                "Python was created in 1991 "
                "by Guido van Rossum."
            ),
        ),
        make_response(
            "provider_b",
            (
                "Python was created in 2001 "
                "by Guido van Rossum."
            ),
        ),
    ]

    result = consensus_engine.build(
        responses,
        task_type="knowledge",
    )

    assert result.disagreements

