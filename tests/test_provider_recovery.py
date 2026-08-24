from backend.app.core.kernel import kernel

from backend.app.providers.provider_manager import (
    provider_manager,
)

from backend.app.providers.health.provider_cooldown import (
    provider_cooldown,
)

from backend.app.providers.health.recovery_manager import (
    ProviderRecoveryManager,
)


def test_expired_cooldown_is_detected():

    provider_cooldown.set(
        provider="ollama",
        reason="OFFLINE",
        seconds=-1,
    )

    assert provider_cooldown.is_expired(
        "ollama"
    )

    assert "ollama" in (
        provider_cooldown.expired_providers()
    )

    provider_cooldown.clear(
        "ollama"
    )


def test_recovery_schedule_does_not_block():

    kernel.start()

    provider_cooldown.set(
        provider="ollama",
        reason="OFFLINE",
        seconds=-1,
    )

    scheduled = (
        provider_manager.trigger_recovery()
    )

    print(
        "\nRECOVERY SCHEDULED:",
        scheduled,
    )

    assert "ollama" in scheduled

    provider_cooldown.clear(
        "ollama"
    )


def test_recovery_success():

    kernel.start()

    manager = ProviderRecoveryManager()

    from backend.app.providers.health import capability_probe

    class FakeResult:
        operational = "READY"
        detail = "Fake recovery success."

    original_probe = (
        capability_probe.capability_probe.probe
    )

    provider_cooldown.set(
        provider="ollama",
        reason="OFFLINE",
        seconds=-1,
    )

    try:

        capability_probe.capability_probe.probe = (
            lambda provider_name: FakeResult()
        )

        manager._recover(
            "ollama"
        )

        state = (
            provider_manager.get_operational_state(
                "ollama"
            )
        )

        assert state is not None

        assert (
            state.operational.value
            == "READY"
        )

        assert (
            state.connectivity
            == "ONLINE"
        )

        assert state.usable is True

        assert (
            provider_manager.provider_is_usable(
                "ollama"
            )
            is True
        )

        assert not provider_cooldown.is_active(
            "ollama"
        )

    finally:

        capability_probe.capability_probe.probe = (
            original_probe
        )

        provider_cooldown.clear(
            "ollama"
        )

        manager.shutdown()


def test_failed_recovery_restarts_cooldown():

    kernel.start()

    manager = ProviderRecoveryManager()

    from backend.app.providers.health import capability_probe

    class FakeResult:
        operational = "OFFLINE"
        detail = "Still offline."

    original_probe = (
        capability_probe.capability_probe.probe
    )

    provider_cooldown.set(
        provider="ollama",
        reason="OFFLINE",
        seconds=-1,
    )

    try:

        capability_probe.capability_probe.probe = (
            lambda provider_name: FakeResult()
        )

        manager._recover(
            "ollama"
        )

        assert provider_cooldown.is_active(
            "ollama"
        )

        assert (
            provider_cooldown.reason(
                "ollama"
            )
            == "OFFLINE"
        )

        state = (
            provider_manager.get_operational_state(
                "ollama"
            )
        )

        assert state is not None

        assert (
            state.operational.value
            == "OFFLINE"
        )

        assert state.usable is False

    finally:

        capability_probe.capability_probe.probe = (
            original_probe
        )

        provider_cooldown.clear(
            "ollama"
        )

        manager.shutdown()
