from backend.app.providers.provider_response import (
    ProviderResponse,
)

from backend.app.providers.judge_result import (
    JudgeResult,
)

from backend.app.providers.response_evaluator import (
    response_evaluator,
)


class AIJudge:
    """
    QIP Judge.

    Uses ResponseEvaluator as the quality scoring layer
    and applies independent acceptance rules before
    marking a response as verified.
    """

    MIN_CONTENT_WORDS = 2
    MIN_VERIFIED_SCORE = 0.60

    def judge(
        self,
        response: ProviderResponse,
        task_type: str | None = None,
    ) -> JudgeResult:

        # -------------------------
        # Provider failed
        # -------------------------

        if not response.success:

            return JudgeResult(
                provider=response.provider,
                score=0.0,
                factuality=0.0,
                completeness=0.0,
                consistency=0.0,
                relevance=0.0,
                reasoning=(
                    response.error
                    or "Provider failed."
                ),
                verified=False,
            )

        # -------------------------
        # Empty response
        # -------------------------

        if not response.text.strip():

            return JudgeResult(
                provider=response.provider,
                score=0.0,
                factuality=0.0,
                completeness=0.0,
                consistency=0.0,
                relevance=0.0,
                reasoning="Empty provider response.",
                verified=False,
            )

        # -------------------------
        # Automatic evaluation
        # -------------------------

        evaluation = response_evaluator.evaluate(
            response,
            task_type=task_type,
        )

        score = round(
            evaluation.score,
            3,
        )

        # -------------------------
        # Independent content gate
        # -------------------------

        word_count = len(
            response.text.strip().split()
        )

        content_sufficient = (
            word_count
            >= self.MIN_CONTENT_WORDS
        )

        verified = (
            score >= self.MIN_VERIFIED_SCORE
            and content_sufficient
        )

        task_label = (
            task_type
            if task_type
            else "default"
        )

        if not content_sufficient:

            reasoning = (
                evaluation.reasoning
                + " "
                + (
                    "Judge rejected response: "
                    "insufficient content."
                )
            )

        else:

            reasoning = (
                evaluation.reasoning
                + " "
                + (
                    f"Judge task type: "
                    f"'{task_label}'."
                )
            )

        return JudgeResult(
            provider=response.provider,
            score=score,
            factuality=round(
                evaluation.factuality,
                3,
            ),
            completeness=round(
                evaluation.completeness,
                3,
            ),
            consistency=round(
                evaluation.consistency,
                3,
            ),
            relevance=round(
                evaluation.relevance,
                3,
            ),
            reasoning=reasoning,
            verified=verified,
        )

    def judge_all(
        self,
        responses: list[ProviderResponse],
        task_type: str | None = None,
    ) -> list[JudgeResult]:

        if not responses:
            return []

        return [
            self.judge(
                response,
                task_type=task_type,
            )
            for response in responses
        ]


ai_judge = AIJudge()

