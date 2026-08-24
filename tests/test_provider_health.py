from backend.app.core.kernel import kernel
from backend.app.providers.provider_manager import provider_manager
from backend.app.providers.health.provider_health import (
    provider_health_checker,
)


def test_provider_health():

    kernel.start()

    results = provider_health_checker.check_all()

    print("\n========== PROVIDER HEALTH ==========")

    for result in results:

        print(
            result.provider,
            result.status,
            f"{result.latency:.2f}s",
            result.detail,
        )

        if result.models:
            print(
                "MODELS:",
                result.models[:10],
            )

    print("======================================")

    assert isinstance(
        results,
        list,
    )

    assert set(
        result.provider
        for result in results
    ).issubset(
        set(provider_manager.list_providers())
    )
