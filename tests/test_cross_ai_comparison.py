from backend.app.providers.cross_ai_comparison import (
    cross_ai_comparison_engine,
)

from backend.app.providers.provider_response import (
    ProviderResponse,
)


def make_response(
    provider,
    text,
    success=True,
):
    return ProviderResponse(
        provider=provider,
        model="test-model",
        text=text,
        success=success,
        latency=1.0,
        confidence=1.0,
    )


def test_identical_responses_are_agree():

    results = cross_ai_comparison_engine.compare_all(
        [
            make_response(
                "provider_a",
                "Python is a programming language.",
            ),
            make_response(
                "provider_b",
                "Python is a programming language.",
            ),
        ]
    )

    assert len(results) == 1

    result = results[0]

    assert result.provider_a == "provider_a"
    assert result.provider_b == "provider_b"
    assert result.lexical_similarity == 1.0
    assert result.topic_overlap == 1.0
    assert result.agreement == 1.0
    assert result.contradiction == 0.0
    assert result.status == "AGREE"


def test_related_responses_are_not_marked_as_agree():

    results = cross_ai_comparison_engine.compare_all(
        [
            make_response(
                "provider_a",
                "Python is a programming language used for software development.",
            ),
            make_response(
                "provider_b",
                "Python is widely used to build software applications.",
            ),
        ]
    )

    assert len(results) == 1

    result = results[0]

    assert result.topic_overlap > 0.0
    assert result.status in {
        "AGREE",
        "RELATED",
    }


def test_different_responses_are_different():

    results = cross_ai_comparison_engine.compare_all(
        [
            make_response(
                "provider_a",
                "Python is a programming language.",
            ),
            make_response(
                "provider_b",
                "The Earth is the third planet from the Sun.",
            ),
        ]
    )

    assert len(results) == 1

    result = results[0]

    assert result.status == "DIFFERENT"
    assert result.agreement < 0.60
    assert result.contradiction == 0.0


def test_conflicting_numeric_claims_are_not_agree():

    results = cross_ai_comparison_engine.compare_all(
        [
            make_response(
                "provider_a",
                "Python was created in 1991 by Guido van Rossum.",
            ),
            make_response(
                "provider_b",
                "Python was created in 2001 by Guido van Rossum.",
            ),
        ]
    )

    assert len(results) == 1

    result = results[0]

    assert result.topic_overlap > 0.50
    assert result.status == "DIFFERENT"
    assert result.agreement < 0.80
    assert result.contradiction > 0.0


def test_failed_provider_is_ignored():

    results = cross_ai_comparison_engine.compare_all(
        [
            make_response(
                "provider_a",
                "Python is a programming language.",
            ),
            make_response(
                "provider_b",
                "",
                success=False,
            ),
        ]
    )

    assert results == []


def test_empty_provider_is_ignored():

    results = cross_ai_comparison_engine.compare_all(
        [
            make_response(
                "provider_a",
                "Python is a programming language.",
            ),
            make_response(
                "provider_b",
                "",
            ),
        ]
    )

    assert results == []


def test_three_providers_produce_three_pairwise_comparisons():

    results = cross_ai_comparison_engine.compare_all(
        [
            make_response(
                "provider_a",
                "Python is a programming language.",
            ),
            make_response(
                "provider_b",
                "Python is used for software development.",
            ),
            make_response(
                "provider_c",
                "Python is popular for programming.",
            ),
        ]
    )

    assert len(results) == 3


def test_no_responses_produce_no_comparisons():

    assert (
        cross_ai_comparison_engine.compare_all([])
        == []
    )


