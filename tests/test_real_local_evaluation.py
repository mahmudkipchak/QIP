from backend.app.core.kernel import kernel

from backend.app.providers.provider_manager import (
    provider_manager,
)

from backend.app.providers.provider_request import (
    ProviderRequest,
)

from backend.app.providers.response_evaluator import (
    response_evaluator,
)

from backend.app.providers.consensus_engine import (
    consensus_engine,
)

from backend.app.providers.performance.provider_performance_memory import (
    ProviderPerformanceMemory,
)

from backend.app.providers.performance.performance_recorder import (
    PerformanceRecorder,
)


def test_real_local_evaluation_and_performance():

    kernel.start()

    request = ProviderRequest(
        prompt="What is Python? Answer in one short sentence.",
        messages=[
            {
                "role": "user",
                "content": (
                    "What is Python? "
                    "Answer in one short sentence."
                ),
            }
        ],
        temperature=0.0,
        max_tokens=128,
        stream=False,
    )

    responses = []

    for provider_name in [
        "ollama",
        "lmstudio",
    ]:

        provider = provider_manager.get(
            provider_name,
        )

        response = provider.chat(
            request,
        )

        print(
            f"\n{provider_name.upper()} RESPONSE"
        )

        print(
            "SUCCESS:",
            response.success,
        )

        print(
            "MODEL:",
            response.model,
        )

        print(
            "LATENCY:",
            round(
                response.latency,
                2,
            ),
        )

        print(
            "TEXT:",
            response.text,
        )

        print(
            "CONFIDENCE:",
            response.confidence,
        )

        assert response.success
        assert response.text.strip()

        responses.append(
            response
        )

    # ---------------------------------
    # Real evaluation
    # ---------------------------------

    evaluations = (
        response_evaluator.evaluate_all(
            responses,
        )
    )

    print(
        "\n========== EVALUATIONS =========="
    )

    for evaluation in evaluations:

        print(
            evaluation
        )

        assert evaluation.score > 0.0

        assert (
            0.0
            <= evaluation.latency_score
            <= 1.0
        )

        assert evaluation.completeness > 0.0

        assert evaluation.consistency == 1.0

    # ---------------------------------
    # Consensus + AI Judge
    # ---------------------------------

    consensus = (
        consensus_engine.build(
            responses,
        )
    )

    print(
        "\n========== CONSENSUS =========="
    )

    print(
        "WINNER:",
        consensus.winner,
    )

    print(
        "CONFIDENCE:",
        consensus.confidence,
    )

    print(
        "EVALUATIONS:",
        consensus.evaluations,
    )

    assert consensus.answer.strip()

    assert consensus.winner

    assert (
        consensus.successful_providers
        == 2
    )

    assert len(
        consensus.evaluations
    ) == 2

    # ---------------------------------
    # Performance recording
    # ---------------------------------

    recorder = PerformanceRecorder()

    recorder.record(
        task_type="chat",
        responses=responses,
        evaluations=consensus.evaluations,
    )

    memory = ProviderPerformanceMemory()

    for response in responses:

        profile = memory.get(
            response.provider,
            "chat",
        )

        print(
            "\n========== PERFORMANCE =========="
        )

        print(
            profile
        )

        assert profile.requests >= 1

        assert profile.successes >= 1

        assert (
            profile.success_rate
            > 0.0
        )

        assert (
            profile.avg_latency
            > 0.0
        )

        assert (
            profile.avg_quality
            > 0.0
        )

        assert (
            profile.avg_factuality
            > 0.0
        )

        assert (
            profile.avg_completeness
            > 0.0
        )

        assert (
            profile.avg_consistency
            > 0.0
        )

