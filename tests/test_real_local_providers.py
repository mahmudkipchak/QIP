from backend.app.core.kernel import kernel

from backend.app.providers.provider_manager import (
    provider_manager,
)

from backend.app.providers.provider_request import (
    ProviderRequest,
)

from backend.app.providers.performance.provider_performance_memory import (
    ProviderPerformanceMemory,
)

from backend.app.providers.performance.performance_recorder import (
    PerformanceRecorder,
)


def test_real_local_provider_smoke():

    kernel.start()

    local_providers = [
        "ollama",
        "lmstudio",
    ]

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
        max_tokens=50,
        stream=False,
    )

    recorder = PerformanceRecorder()
    memory = ProviderPerformanceMemory()

    results = []

    for provider_name in local_providers:

        assert provider_manager.exists(
            provider_name
        )

        provider = provider_manager.get(
            provider_name
        )

        response = provider.chat(
            request
        )

        print(
            f"\n{provider_name.upper()}"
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
            round(response.latency, 2),
        )

        print(
            "TEXT:",
            response.text,
        )

        print(
            "ERROR:",
            response.error,
        )

        results.append(
            response
        )

    recorder.record(
        task_type="chat",
        responses=results,
        evaluations=[],
    )

    for response in results:

        profile = memory.get(
            response.provider,
            "chat",
        )

        print(
            "\nPERFORMANCE:",
            profile,
        )

        assert profile.requests >= 1

        if response.success:

            assert profile.successes >= 1

            assert (
                profile.model
                == response.model
            )

            assert (
                profile.avg_latency > 0
            )

        else:

            assert profile.failures >= 1

    # Registry must remain intact.
    assert provider_manager.exists(
        "ollama"
    )

    assert provider_manager.exists(
        "lmstudio"
    )
