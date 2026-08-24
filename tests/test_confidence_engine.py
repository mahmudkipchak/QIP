
from backend.app.providers.confidence_engine import confidence_engine
from backend.app.providers.evaluation_result import EvaluationResult


def make_evaluation(score):

    return EvaluationResult(
        provider="test",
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


def test_confidence_single_score():

    result = confidence_engine.calculate(
        [make_evaluation(0.8)]
    )

    assert result == 0.8


def test_confidence_averages_scores():

    result = confidence_engine.calculate(
        [
            make_evaluation(0.9),
            make_evaluation(0.7),
            make_evaluation(0.8),
        ]
    )

    assert result == 0.8


def test_confidence_stays_in_range():

    result = confidence_engine.calculate(
        [
            make_evaluation(0.0),
            make_evaluation(1.0),
        ]
    )

    assert 0.0 <= result <= 1.0
