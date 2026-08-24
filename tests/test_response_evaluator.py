from backend.app.providers.provider_response import (
    ProviderResponse,
)

from backend.app.providers.response_evaluator import (
    response_evaluator,
)


def test_evaluator_failed_provider():

    response = ProviderResponse(
        provider="test_failed",
        model="test-model",
        text="",
        success=False,
        latency=2.0,
        confidence=0.0,
        error="Provider failed.",
    )

    result = response_evaluator.evaluate(
        response,
    )

    assert result.score == 0.0
    assert result.factuality == 0.0
    assert result.completeness == 0.0
    assert result.consistency == 0.0
    assert result.latency_score == 0.0


def test_evaluator_valid_response_stays_in_range():

    response = ProviderResponse(
        provider="test",
        model="test-model",
        text=(
            "Python is a programming language "
            "used for software development."
        ),
        success=True,
        latency=1.0,
        confidence=1.0,
    )

    result = response_evaluator.evaluate(
        response,
    )

    assert 0.0 <= result.score <= 1.0
    assert 0.0 <= result.factuality <= 1.0
    assert 0.0 <= result.completeness <= 1.0
    assert 0.0 <= result.consistency <= 1.0
    assert 0.0 <= result.latency_score <= 1.0


def test_evaluator_empty_success_response():

    response = ProviderResponse(
        provider="test",
        model="test-model",
        text="",
        success=True,
        latency=1.0,
        confidence=1.0,
    )

    result = response_evaluator.evaluate(
        response,
    )

    assert result.score == 0.0
    assert result.completeness == 0.0


def test_evaluator_fast_response_has_better_latency_score():

    fast = ProviderResponse(
        provider="fast",
        model="test-model",
        text="Valid answer.",
        success=True,
        latency=2.0,
        confidence=1.0,
    )

    slow = ProviderResponse(
        provider="slow",
        model="test-model",
        text="Valid answer.",
        success=True,
        latency=10.0,
        confidence=1.0,
    )

    fast_result = response_evaluator.evaluate(
        fast,
    )

    slow_result = response_evaluator.evaluate(
        slow,
    )

    assert (
        fast_result.latency_score
        > slow_result.latency_score
    )


def test_evaluator_completeness_does_not_exceed_one():

    response = ProviderResponse(
        provider="test",
        model="test-model",
        text="x" * 5000,
        success=True,
        latency=1.0,
        confidence=1.0,
    )

    result = response_evaluator.evaluate(
        response,
    )

    assert result.completeness <= 1.0
