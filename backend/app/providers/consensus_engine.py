from backend.app.providers.provider_response import (
    ProviderResponse,
)

from backend.app.providers.response_evaluator import (
    response_evaluator,
)

from backend.app.providers.confidence_engine import (
    confidence_engine,
)

from backend.app.providers.disagreement_detector import (
    disagreement_detector,
)

from backend.app.providers.cross_ai_comparison import (
    cross_ai_comparison_engine,
)

from backend.app.providers.ai_judge import (
    ai_judge,
)

from backend.app.providers.synthesis_engine import (
    synthesis_engine,
)

from backend.app.providers.consensus_result import (
    ConsensusResult,
)

from backend.app.providers.evidence._engine import (
    evidence_engine,
)


class ConsensusEngine:
    """
    Consensus Engine V3.

    Pipeline:

        Provider Responses
            ↓
        Task-aware Response Evaluator
            ↓
        AI Judge
            ↓
        Cross-AI Comparison
            ↓
        Disagreement Detector
            ↓
        Evidence Engine
            ↓
        Confidence Engine V2
            ↓
        Best provider selection
            ↓
        Synthesis Engine V3
            ↓
        Final synthesized answer
    """

    def build(
        self,
        responses: list[ProviderResponse],
        task_type: str | None = None,
    ) -> ConsensusResult:

        # -------------------------
        # No responses
        # -------------------------

        if not responses:

            return ConsensusResult(
                answer="",
                confidence=0.0,
                winner="",
                disagreements=[
                    "No provider responses."
                ],
                evaluations=[],
                providers_used=0,
                successful_providers=0,
                judge_results=[],
                comparisons=[],
            )

        # -------------------------
        # Task-aware evaluation
        # -------------------------

        evaluations = (
            response_evaluator.evaluate_all(
                responses,
                task_type=task_type,
            )
        )

        # -------------------------
        # Successful providers
        # -------------------------

        successful = [
            response
            for response in responses
            if response.success
            and response.text.strip()
        ]

        # -------------------------
        # Cross-AI comparison
        # -------------------------

        comparisons = (
            cross_ai_comparison_engine.compare_all(
                successful,
            )
        )

        # -------------------------
        # No successful providers
        # -------------------------

        if not successful:

            return ConsensusResult(
                answer="",
                confidence=0.0,
                winner="",
                disagreements=[
                    "All providers failed."
                ],
                evaluations=evaluations,
                providers_used=len(responses),
                successful_providers=0,
                judge_results=[],
                comparisons=comparisons,
            )

        # -------------------------
        # AI Judge
        # -------------------------

        judge_results = ai_judge.judge_all(
            successful,
            task_type=task_type,
        )

        verified = [
            result
            for result in judge_results
            if result.verified
        ]

        # -------------------------
        # Evidence Engine
        # -------------------------

        evidence = []

        for response in successful:

            evidence.extend(
                evidence_engine.verify_claims(
                    response.text,
                )
            )

        # -------------------------
        # Disagreements
        # -------------------------

        disagreements = (
            disagreement_detector.detect(
                successful,
                comparisons=comparisons,
            )
        )

        # -------------------------
        # Confidence V2
        # -------------------------

        confidence = (
            confidence_engine.calculate(
                evaluations,
                judge_results=judge_results,
                disagreements=disagreements,
            )
        )

        # -------------------------
        # Select winner
        # -------------------------

        if verified:

            best_judge = max(
                verified,
                key=lambda result: result.score,
            )

            winner = next(
                response
                for response in successful
                if response.provider
                == best_judge.provider
            )

        else:

            best_evaluation = max(
                evaluations,
                key=lambda item: item.score,
            )

            winner = next(
                response
                for response in successful
                if response.provider
                == best_evaluation.provider
            )

        # -------------------------
        # Synthesis Engine V3
        # -------------------------

        answer = winner.text

        if (
            len(successful) >= 2
            and verified
        ):

            try:

                synthesized = (
                    synthesis_engine.synthesize(
                        responses=successful,
                        synthesizer=winner.provider,
                    )
                )

                if (
                    synthesized.success
                    and synthesized.text.strip()
                ):

                    answer = synthesized.text

            except Exception:
                # Synthesis failure must never
                # break the consensus pipeline.
                answer = winner.text

        # -------------------------
        # Result
        # -------------------------

        return ConsensusResult(
            answer=answer,
            confidence=confidence,
            winner=winner.provider,
            disagreements=disagreements,
            evaluations=evaluations,
            providers_used=len(responses),
            successful_providers=len(
                successful
            ),
            judge_results=judge_results,
            comparisons=comparisons,
            evidence=evidence,
        )


consensus_engine = ConsensusEngine()
