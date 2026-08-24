import re

from backend.app.providers.provider_response import ProviderResponse
from backend.app.providers.comparison_result import ComparisonResult


class CrossAIComparisonEngine:
    """
    Pairwise comparison of successful AI provider responses.

    V1 uses deterministic lexical signals only.
    Semantic verification belongs to the AI Judge / verification layer.
    """

    def compare(
        self,
        first: ProviderResponse,
        second: ProviderResponse,
    ) -> ComparisonResult:

        first_text = self._normalize(first.text)
        second_text = self._normalize(second.text)

        if not first_text or not second_text:

            return ComparisonResult(
                provider_a=first.provider,
                provider_b=second.provider,
                lexical_similarity=0.0,
                topic_overlap=0.0,
                agreement=0.0,
                contradiction=0.0,
                status="INSUFFICIENT_DATA",
            )

        first_words = set(first_text.split())
        second_words = set(second_text.split())

        lexical_similarity = self._jaccard(
            first_words,
            second_words,
        )

        topic_overlap = self._topic_overlap(
            first_words,
            second_words,
        )

        agreement = min(
            1.0,
            (
                lexical_similarity * 0.60
                + topic_overlap * 0.40
            ),
        )

        contradiction = 0.0

        numeric_conflict = self._numeric_conflict(
            first_text,
            second_text,
            topic_overlap,
            lexical_similarity,
        )

        if numeric_conflict:
            contradiction = 1.0
            agreement *= 0.25
            status = "DIFFERENT"

        elif lexical_similarity >= 0.80:
            status = "AGREE"

        elif topic_overlap >= 0.50:
            status = "RELATED"

        else:
            status = "DIFFERENT"

        return ComparisonResult(
            provider_a=first.provider,
            provider_b=second.provider,
            lexical_similarity=round(
                lexical_similarity,
                4,
            ),
            topic_overlap=round(
                topic_overlap,
                4,
            ),
            agreement=round(
                agreement,
                4,
            ),
            contradiction=round(
                contradiction,
                4,
            ),
            status=status,
        )

    def compare_all(
        self,
        responses: list[ProviderResponse],
    ) -> list[ComparisonResult]:

        successful = [
            response
            for response in responses
            if response.success
            and response.text.strip()
        ]

        results: list[ComparisonResult] = []

        for index, first in enumerate(successful):

            for second in successful[index + 1:]:

                results.append(
                    self.compare(
                        first,
                        second,
                    )
                )

        return results

    def _normalize(
        self,
        text: str,
    ) -> str:

        return " ".join(
            text.lower().split()
        )

    def _jaccard(
        self,
        first: set[str],
        second: set[str],
    ) -> float:

        union = first | second

        if not union:
            return 0.0

        return len(
            first & second
        ) / len(union)

    def _numeric_conflict(
        self,
        first: str,
        second: str,
        topic_overlap: float,
        lexical_similarity: float,
    ) -> bool:

        if topic_overlap < 0.50:
            return False

        if lexical_similarity < 0.50:
            return False

        first_numbers = set(
            re.findall(
                r"\b\d+(?:[.,]\d+)?\b",
                first,
            )
        )

        second_numbers = set(
            re.findall(
                r"\b\d+(?:[.,]\d+)?\b",
                second,
            )
        )

        if not first_numbers or not second_numbers:
            return False

        return first_numbers != second_numbers

    def _topic_overlap(
        self,
        first: set[str],
        second: set[str],
    ) -> float:

        if not first or not second:
            return 0.0

        smaller = min(
            len(first),
            len(second),
        )

        if smaller == 0:
            return 0.0

        return len(
            first & second
        ) / smaller


cross_ai_comparison_engine = CrossAIComparisonEngine()
