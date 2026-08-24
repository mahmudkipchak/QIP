from backend.app.providers.provider_response import (
    ProviderResponse,
)

from backend.app.providers.evaluation_result import (
    EvaluationResult,
)


class ResponseEvaluator:
    """
    Task-aware evaluator for provider responses.

    The evaluator keeps backward compatibility:
        evaluate(response)

    and additionally supports:
        evaluate(response, task_type="code")

    Task-specific weighting changes how quality is scored,
    while all individual metrics remain in the range 0..1.
    """

    DEFAULT_WEIGHTS = {
        "factuality": 0.35,
        "completeness": 0.25,
        "consistency": 0.20,
        "latency": 0.20,
    }

    TASK_WEIGHTS = {
        "chat": {
            "factuality": 0.25,
            "completeness": 0.20,
            "consistency": 0.25,
            "latency": 0.30,
        },
        "knowledge": {
            "factuality": 0.40,
            "completeness": 0.30,
            "consistency": 0.20,
            "latency": 0.10,
        },
        "code": {
            "factuality": 0.40,
            "completeness": 0.25,
            "consistency": 0.25,
            "latency": 0.10,
        },
        "reasoning": {
            "factuality": 0.35,
            "completeness": 0.25,
            "consistency": 0.30,
            "latency": 0.10,
        },
        "search": {
            "factuality": 0.40,
            "completeness": 0.25,
            "consistency": 0.20,
            "latency": 0.15,
        },
        "image": {
            "factuality": 0.25,
            "completeness": 0.25,
            "consistency": 0.20,
            "latency": 0.30,
        },
    }

    def _weights(
        self,
        task_type: str | None,
    ) -> dict[str, float]:

        if not task_type:
            return self.DEFAULT_WEIGHTS.copy()

        return self.TASK_WEIGHTS.get(
            task_type,
            self.DEFAULT_WEIGHTS,
        ).copy()

    def evaluate(
        self,
        response: ProviderResponse,
        task_type: str | None = None,
    ) -> EvaluationResult:

        # ---------------------------------
        # Failed provider
        # ---------------------------------

        if not response.success:

            return EvaluationResult(
                provider=response.provider,
                score=0.0,
                confidence=0.0,
                factuality=0.0,
                completeness=0.0,
                consistency=0.0,
                latency_score=0.0,
                reasoning=(
                    response.error
                    or "Provider failed."
                ),
            )

        # ---------------------------------
        # Empty provider response
        # ---------------------------------

        text = response.text.strip()

        if not text:

            return EvaluationResult(
                provider=response.provider,
                score=0.0,
                confidence=0.0,
                factuality=0.0,
                completeness=0.0,
                consistency=0.0,
                latency_score=0.0,
                reasoning=(
                    "Provider returned an empty response."
                ),
            )

        # ---------------------------------
        # Latency
        # ---------------------------------

        latency_score = max(
            0.0,
            min(
                1.0,
                1.0 - response.latency / 20.0,
            ),
        )

        # ---------------------------------
        # Completeness
        # ---------------------------------

        text_length = len(text)

        completeness = min(
            1.0,
            text_length / 800.0,
        )

        # ---------------------------------
        # Factuality
        # ---------------------------------

        factuality = max(
            0.0,
            min(
                1.0,
                response.confidence,
            ),
        )

        # ---------------------------------
        # Consistency
        # ---------------------------------

        consistency = 1.0

        # ---------------------------------
        # Task-specific weights
        # ---------------------------------

        weights = self._weights(
            task_type,
        )

        score = (
            factuality
            * weights["factuality"]
            + completeness
            * weights["completeness"]
            + consistency
            * weights["consistency"]
            + latency_score
            * weights["latency"]
        )

        score = max(
            0.0,
            min(
                1.0,
                score,
            ),
        )

        task_label = (
            task_type
            if task_type
            else "default"
        )

        return EvaluationResult(
            provider=response.provider,
            score=score,
            confidence=factuality,
            factuality=factuality,
            completeness=completeness,
            consistency=consistency,
            latency_score=latency_score,
            reasoning=(
                "Task-aware weighted evaluation "
                f"completed for '{task_label}'."
            ),
        )

    def evaluate_all(
        self,
        responses: list[ProviderResponse],
        task_type: str | None = None,
    ) -> list[EvaluationResult]:

        evaluations = [
            self.evaluate(
                response,
                task_type=task_type,
            )
            for response in responses
        ]

        return sorted(
            evaluations,
            key=lambda item: item.score,
            reverse=True,
        )


response_evaluator = ResponseEvaluator()
