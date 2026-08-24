from backend.app.providers.confidence_engine import (
    confidence_engine,
)

from backend.app.providers.evaluation_result import (
    EvaluationResult,
)

from backend.app.providers.judge_result import (
    JudgeResult,
)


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


def make_judge(
    provider,
    score,
    verified,
):
    return JudgeResult(
        provider=provider,
        score=score,
        factuality=score,
        completeness=score,
        consistency=score,
        relevance=score,
        verified=verified,
    )


def test_confidence_v2_accepts_judge_results():

    evaluations = [
        make_evaluation(
            "provider_a",
            0.90,
        ),
    ]

    judges = [
        make_judge(
            "provider_a",
            0.90,
            True,
        ),
    ]

    result = confidence_engine.calculate(
        evaluations,
        judge_results=judges,
    )

    assert 0.0 <= result <= 1.0


def test_unverified_response_does_not_increase_confidence():

    evaluations = [
        make_evaluation(
            "provider_a",
            0.90,
        ),
    ]

    verified = [
        make_judge(
            "provider_a",
            0.90,
            True,
        ),
    ]

    rejected = [
        make_judge(
            "provider_a",
            0.90,
            False,
        ),
    ]

    confidence_verified = (
        confidence_engine.calculate(
            evaluations,
            judge_results=verified,
        )
    )

    confidence_rejected = (
        confidence_engine.calculate(
            evaluations,
            judge_results=rejected,
        )
    )

    assert (
        confidence_rejected
        <= confidence_verified
    )


def test_disagreement_reduces_confidence():

    evaluations = [
        make_evaluation(
            "provider_a",
            0.90,
        ),
        make_evaluation(
            "provider_b",
            0.88,
        ),
    ]

    judges = [
        make_judge(
            "provider_a",
            0.90,
            True,
        ),
        make_judge(
            "provider_b",
            0.88,
            True,
        ),
    ]

    without_disagreement = (
        confidence_engine.calculate(
            evaluations,
            judge_results=judges,
            disagreements=[],
        )
    )

    with_disagreement = (
        confidence_engine.calculate(
            evaluations,
            judge_results=judges,
            disagreements=[
                "provider_a vs provider_b"
            ],
        )
    )

    assert (
        with_disagreement
        <= without_disagreement
    )


def test_multiple_verified_providers_can_increase_confidence():

    one = [
        make_evaluation(
            "provider_a",
            0.90,
        ),
    ]

    one_judge = [
        make_judge(
            "provider_a",
            0.90,
            True,
        ),
    ]

    multiple = [
        make_evaluation(
            "provider_a",
            0.90,
        ),
        make_evaluation(
            "provider_b",
            0.90,
        ),
    ]

    multiple_judges = [
        make_judge(
            "provider_a",
            0.90,
            True,
        ),
        make_judge(
            "provider_b",
            0.90,
            True,
        ),
    ]

    one_confidence = (
        confidence_engine.calculate(
            one,
            judge_results=one_judge,
            disagreements=[],
        )
    )

    multiple_confidence = (
        confidence_engine.calculate(
            multiple,
            judge_results=multiple_judges,
            disagreements=[],
        )
    )

    assert (
        multiple_confidence
        >= one_confidence
    )


def test_confidence_v2_stays_in_range():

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

    judges = [
        make_judge(
            "provider_a",
            1.0,
            True,
        ),
        make_judge(
            "provider_b",
            1.0,
            True,
        ),
    ]

    result = confidence_engine.calculate(
        evaluations,
        judge_results=judges,
        disagreements=[],
    )

    assert 0.0 <= result <= 1.0

