from backend.app.providers.provider_response import (
    ProviderResponse,
)

from backend.app.providers.comparison_result import (
    ComparisonResult,
)

from backend.app.providers.cross_ai_comparison import (
    cross_ai_comparison_engine,
)


class DisagreementDetector:
    """
    Detects potential disagreement between provider responses.

    V2 uses pairwise Cross-AI comparison results when available.

    A disagreement candidate requires:
        - DIFFERENT comparison status
        - meaningful topic overlap

    Different topics are not considered disagreements.

    Semantic/factual confirmation belongs to the
    verification layer.
    """

    MIN_TOPIC_OVERLAP = 0.60

    def detect(
        self,
        responses: list[ProviderResponse],
        comparisons: list[ComparisonResult] | None = None,
    ) -> list[str]:

        successful = [
            response
            for response in responses
            if response.success
            and response.text.strip()
        ]

        if len(successful) <= 1:
            return []

        # ---------------------------------
        # V2: use pairwise comparisons
        # ---------------------------------

        if comparisons is None:

            comparisons = (
                cross_ai_comparison_engine.compare_all(
                    successful,
                )
            )

        disagreements: list[str] = []

        for comparison in comparisons:

            if (
                comparison.status != "DIFFERENT"
            ):
                continue

            if (
                comparison.topic_overlap
                < self.MIN_TOPIC_OVERLAP
            ):
                continue

            disagreements.append(
                f"{comparison.provider_a} "
                f"vs "
                f"{comparison.provider_b}"
            )

        return disagreements

    def _is_different(
        self,
        first: str,
        second: str,
    ) -> bool:

        first_words = set(
            first.lower().split()
        )

        second_words = set(
            second.lower().split()
        )

        if not first_words or not second_words:
            return False

        intersection = (
            first_words & second_words
        )

        union = (
            first_words | second_words
        )

        similarity = (
            len(intersection) / len(union)
        )

        return similarity < 0.20


disagreement_detector = DisagreementDetector()

