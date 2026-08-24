from backend.app.providers.disagreement_detector import (
    disagreement_detector,
)

from backend.app.providers.provider_response import (
    ProviderResponse,
)

from backend.app.providers.comparison_result import (
    ComparisonResult,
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


def test_disagreement_single_response_is_empty():

    result = disagreement_detector.detect(
        [
            make_response(
                "provider_a",
                "Python is a programming language.",
            )
        ]
    )

    assert result == []


def test_disagreement_identical_responses():

    result = disagreement_detector.detect(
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

    assert result == []


def test_disagreement_different_topics_are_not_disagreement():

    result = disagreement_detector.detect(
        [
            make_response(
                "provider_a",
                "Python is a programming language.",
            ),
            make_response(
                "provider_b",
                "The Earth is a planet in the Solar System.",
            ),
        ]
    )

    assert result == []


def test_disagreement_related_responses_are_not_disagreement():

    comparisons = [
        ComparisonResult(
            provider_a="provider_a",
            provider_b="provider_b",
            lexical_similarity=0.30,
            topic_overlap=0.50,
            agreement=0.40,
            contradiction=0.0,
            status="RELATED",
        )
    ]

    result = disagreement_detector.detect(
        [
            make_response(
                "provider_a",
                "Python is a programming language.",
            ),
            make_response(
                "provider_b",
                "Python is used for software development.",
            ),
        ],
        comparisons=comparisons,
    )

    assert result == []


def test_disagreement_potential_conflict_is_detected():

    comparisons = [
        ComparisonResult(
            provider_a="provider_a",
            provider_b="provider_b",
            lexical_similarity=0.25,
            topic_overlap=0.75,
            agreement=0.20,
            contradiction=0.0,
            status="DIFFERENT",
        )
    ]

    result = disagreement_detector.detect(
        [
            make_response(
                "provider_a",
                "Python was created in 1991.",
            ),
            make_response(
                "provider_b",
                "Python was created in 2001.",
            ),
        ],
        comparisons=comparisons,
    )

    assert result == [
        "provider_a vs provider_b"
    ]


def test_disagreement_ignores_failed_responses():

    result = disagreement_detector.detect(
        [
            make_response(
                "provider_a",
                "Python is a programming language.",
            ),
            ProviderResponse(
                provider="provider_b",
                model="test-model",
                text="",
                success=False,
                latency=1.0,
                confidence=0.0,
                error="Provider failed.",
            ),
        ]
    )

    assert result == []


def test_disagreement_ignores_empty_responses():

    result = disagreement_detector.detect(
        [
            make_response(
                "provider_a",
                "Python is a programming language.",
            ),
            ProviderResponse(
                provider="provider_b",
                model="test-model",
                text="",
                success=True,
                latency=1.0,
                confidence=1.0,
            ),
        ]
    )

    assert result == []


def test_disagreement_uses_pairwise_comparisons():

    comparisons = [
        ComparisonResult(
            provider_a="provider_a",
            provider_b="provider_b",
            lexical_similarity=0.20,
            topic_overlap=0.80,
            agreement=0.20,
            contradiction=0.0,
            status="DIFFERENT",
        ),
        ComparisonResult(
            provider_a="provider_a",
            provider_b="provider_c",
            lexical_similarity=0.90,
            topic_overlap=1.00,
            agreement=0.95,
            contradiction=0.0,
            status="AGREE",
        ),
        ComparisonResult(
            provider_a="provider_b",
            provider_b="provider_c",
            lexical_similarity=0.25,
            topic_overlap=0.75,
            agreement=0.20,
            contradiction=0.0,
            status="DIFFERENT",
        ),
    ]

    result = disagreement_detector.detect(
        [
            make_response(
                "provider_a",
                "Python was created in 1991.",
            ),
            make_response(
                "provider_b",
                "Python was created in 2001.",
            ),
            make_response(
                "provider_c",
                "Python was created in 1991.",
            ),
        ],
        comparisons=comparisons,
    )

    assert result == [
        "provider_a vs provider_b",
        "provider_b vs provider_c",
    ]
