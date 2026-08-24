from backend.app.core.kernel import kernel
from backend.app.providers.provider_manager import provider_manager
from backend.app.providers.multi_provider_executor import (
    multi_provider_executor,
)
from backend.app.providers.provider_request import ProviderRequest
from backend.app.providers.health.provider_cooldown import (
    provider_cooldown,
)


def test_executor_filters_unusable_providers():

    kernel.start()

    provider_cooldown.set(
        provider="ollama",
        reason="TEST_COOLDOWN",
        seconds=60,
    )

    try:

        providers = [
            "ollama",
            "lmstudio",
            "gemini",
            "claude",
        ]

        selected = (
            multi_provider_executor._select_usable(
                providers
            )
        )

        print(
            "\nSELECTED:",
            selected,
        )

        assert "ollama" not in selected
        assert "gemini" not in selected
        assert "claude" not in selected

        lmstudio_state = (
            provider_manager.get_operational_state(
                "lmstudio"
            )
        )

        assert lmstudio_state is not None

        if lmstudio_state.usable:
            assert "lmstudio" in selected
        else:
            assert "lmstudio" not in selected

    finally:

        provider_cooldown.clear(
            "ollama"
        )


def test_executor_keeps_registry_intact():

    kernel.start()

    providers_before = (
        provider_manager.list_providers()
    )

    provider_cooldown.set(
        provider="ollama",
        reason="TEST_COOLDOWN",
        seconds=60,
    )

    try:

        selected = (
            multi_provider_executor._select_usable(
                providers_before
            )
        )

        providers_after = (
            provider_manager.list_providers()
        )

        print(
            "\nALL PROVIDERS:",
            providers_after,
        )

        print(
            "SELECTED:",
            selected,
        )

        assert providers_after == providers_before

        assert "ollama" in providers_after
        assert "lmstudio" in providers_after
        assert "openai" in providers_after
        assert "gemini" in providers_after
        assert "claude" in providers_after

    finally:

        provider_cooldown.clear(
            "ollama"
        )


def test_executor_empty_when_all_unusable():

    kernel.start()

    providers = [
        "ollama",
        "lmstudio",
        "openai",
    ]

    for provider in providers:

        provider_cooldown.set(
            provider=provider,
            reason="TEST_COOLDOWN",
            seconds=60,
        )

    try:

        request = ProviderRequest(
            prompt="test",
            messages=[
                {
                    "role": "user",
                    "content": "test",
                }
            ],
            max_tokens=5,
        )

        result = multi_provider_executor.execute(
            providers,
            request,
        )

        print(
            "\nEXECUTOR RESULT:",
            result,
        )

        assert result == []

    finally:

        for provider in providers:

            provider_cooldown.clear(
                provider
            )
