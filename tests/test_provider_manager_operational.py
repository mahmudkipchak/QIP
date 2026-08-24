from backend.app.core.kernel import kernel
from backend.app.providers.provider_manager import (
    provider_manager,
)


def test_provider_manager_keeps_all_providers():

    kernel.start()

    providers = (
        provider_manager.list_providers()
    )

    print(
        "\nALL PROVIDERS:",
        providers,
    )

    assert "ollama" in providers
    assert "lmstudio" in providers
    assert "openai" in providers
    assert "gemini" in providers
    assert "claude" in providers


def test_provider_manager_usable_providers():

    kernel.start()

    usable = (
        provider_manager.usable_providers(
            refresh=True
        )
    )

    print(
        "\nUSABLE PROVIDERS:",
        usable,
    )

    assert isinstance(
        usable,
        list,
    )

    assert "ollama" in usable

    # Gemini and Claude currently have no keys.
    assert "gemini" not in usable
    assert "claude" not in usable

    # LM Studio must match its actual operational state.
    lmstudio_state = (
        provider_manager.get_operational_state(
            "lmstudio"
        )
    )

    assert lmstudio_state is not None

    if lmstudio_state.usable:
        assert "lmstudio" in usable
    else:
        assert "lmstudio" not in usable


def test_provider_manager_respects_cooldown():

    kernel.start()

    from backend.app.providers.health.provider_cooldown import (
        provider_cooldown,
    )

    provider_cooldown.set(
        provider="ollama",
        reason="TEST_COOLDOWN",
        seconds=60,
    )

    usable = (
        provider_manager.usable_providers()
    )

    print(
        "\nUSABLE DURING COOLDOWN:",
        usable,
    )

    assert "ollama" not in usable

    provider_cooldown.clear(
        "ollama"
    )

    usable_after = (
        provider_manager.usable_providers()
    )

    assert "ollama" in usable_after
