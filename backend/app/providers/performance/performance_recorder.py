from backend.app.providers.performance.provider_performance_memory import (
    provider_performance_memory,
)

from backend.app.providers.provider_response import (
    ProviderResponse,
)

from backend.app.providers.evaluation_result import (
    EvaluationResult,
)


class PerformanceRecorder:
    """
    Converts execution results into persistent
    provider performance history.

    Successful responses contribute to quality metrics.

    Failed responses contribute to:
        - requests
        - failures
        - latency
        - success_rate

    Failed responses do NOT turn quality metrics into zero.
    """

    def record(
        self,
        task_type: str,
        responses: list[ProviderResponse],
        evaluations: list[EvaluationResult],
    ) -> None:

        evaluation_map = {
            evaluation.provider: evaluation
            for evaluation in evaluations
        }

        for response in responses:

            evaluation = (
                evaluation_map.get(
                    response.provider,
                )
            )

            if response.success and evaluation is not None:

                quality = evaluation.score
                factuality = evaluation.factuality
                completeness = evaluation.completeness
                consistency = evaluation.consistency

            else:

                # Failed providers must not receive
                # artificial zero-quality samples.
                #
                # ProviderPerformanceMemory.record()
                # ignores these values when success=False.

                quality = 0.0
                factuality = 0.0
                completeness = 0.0
                consistency = 0.0

            provider_performance_memory.record(
                provider=response.provider,
                task_type=task_type,
                model=response.model,
                success=response.success,
                latency=response.latency,
                quality=quality,
                factuality=factuality,
                completeness=completeness,
                consistency=consistency,
            )


performance_recorder = PerformanceRecorder()