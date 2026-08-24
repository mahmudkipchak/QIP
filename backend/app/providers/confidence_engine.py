from backend.app.providers.evaluation_result import (
    EvaluationResult,
)

from backend.app.providers.judge_result import (
    JudgeResult,
)


class ConfidenceEngine:
    """
    Calculates confidence of the final answer.

    V2 considers:

    - provider evaluation quality
    - Judge verification
    - disagreements between providers

    Backward compatible:

        calculate(evaluations)
    """

    def calculate(
        self,
        evaluations: list[EvaluationResult],
        judge_results: list[JudgeResult] | None = None,
        disagreements: list[str] | None = None,
    ) -> float:

        if not evaluations:
            return 0.0

        disagreements = (
            disagreements
            if disagreements is not None
            else []
        )

        # --------------------------------------------------
        # Backward-compatible mode
        # --------------------------------------------------

        if judge_results is None:

            total = sum(
                evaluation.score
                for evaluation in evaluations
            )

            confidence = (
                total / len(evaluations)
            )

            return round(
                max(
                    0.0,
                    min(
                        1.0,
                        confidence,
                    ),
                ),
                3,
            )

        # --------------------------------------------------
        # Evaluation quality
        # --------------------------------------------------

        evaluation_average = (
            sum(
                evaluation.score
                for evaluation in evaluations
            )
            / len(evaluations)
        )

        # --------------------------------------------------
        # Judge quality
        # --------------------------------------------------

        if judge_results:

            verified = [
                result
                for result in judge_results
                if result.verified
            ]

            if verified:

                judge_average = (
                    sum(
                        result.score
                        for result in verified
                    )
                    / len(verified)
                )

            else:

                judge_average = 0.0

        else:

            judge_average = 0.0

        # --------------------------------------------------
        # Verification factor
        # --------------------------------------------------

        if judge_results:

            verified_ratio = (
                len(
                    [
                        result
                        for result in judge_results
                        if result.verified
                    ]
                )
                / len(judge_results)
            )

        else:

            verified_ratio = 0.0

        # --------------------------------------------------
        # Base confidence
        #
        # Evaluation remains the main quality signal.
        # Judge verification strengthens or weakens it.
        # --------------------------------------------------

        if judge_results:

            confidence = (
                evaluation_average * 0.55
                + judge_average * 0.30
                + verified_ratio * 0.15
            )

        else:

            confidence = (
                evaluation_average
            )

        # --------------------------------------------------
        # Disagreement penalty
        #
        # Each detected disagreement reduces confidence.
        # The penalty is deliberately capped.
        # --------------------------------------------------

        if disagreements:

            disagreement_penalty = min(
                0.30,
                0.10 * len(disagreements),
            )

            confidence -= (
                disagreement_penalty
            )

        # --------------------------------------------------
        # Clamp
        # --------------------------------------------------

        confidence = max(
            0.0,
            min(
                1.0,
                confidence,
            ),
        )

        return round(
            confidence,
            3,
        )


confidence_engine = ConfidenceEngine()
