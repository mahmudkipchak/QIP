from backend.app.providers.confidence_engine import confidence_engine
from backend.app.providers.evaluation_result import EvaluationResult


def make_evaluation(
    provider,
    score,
):
    return EvaluationResult(
        provider=provider,
        score=score,
        confidence=score,
        factuality=score,
        completeness=score,
        consistency=score,
        latency_score=score,
    )


def test_confidence_empty_is_zero():

    result = confidence_engine.calculate([])

    assert result == 0.0


def test_confidence_single_high_quality_response():

    evaluations = [
        make_evaluation(
            "provider_a",
            0.95,
        )
    ]

    result = confidence_engine.calculate(
        evaluations
    )

    assert result == 0.95


def test_confidence_multiple_agreeing_high_quality_responses():

    evaluations = [
        make_evaluation(
            "provider_a",
            0.95,
        ),
        make_evaluation(
            "provider_b",
            0.94,
        ),
        make_evaluation(
            "provider_c",
            0.93,
        ),
    ]

    result = confidence_engine.calculate(
        evaluations
    )

    assert result >= 0.90


def test_confidence_low_quality_responses_stays_low():

    evaluations = [
        make_evaluation(
            "provider_a",
            0.30,
        ),
        make_evaluation(
            "provider_b",
            0.25,
        ),
    ]

    result = confidence_engine.calculate(
        evaluations
    )

    assert result < 0.50


def test_confidence_stays_in_range():

    evaluations = [
        make_evaluation(
            "provider_a",
            1.0,
        ),
        make_evaluation(
            "provider_b",
            1.0,
        ),
    ]

    result = confidence_engine.calculate(
        evaluations
    )

    assert 0.0 <= result <= 1.0


def test_confidence_backward_compatible():

    evaluations = [
        make_evaluation(
            "provider_a",
            0.80,
        ),
        make_evaluation(
            "provider_b",
            0.60,
        ),
    ]

    result = confidence_engine.calculate(
        evaluations
    )

    assert result == 0.70

