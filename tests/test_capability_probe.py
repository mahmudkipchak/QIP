from backend.app.providers.health.capability_probe import (
    CapabilityProbe,
)
from backend.app.providers.health.provider_cooldown import (
    ProviderCooldown,
)
from backend.app.providers.provider_response import (
    ProviderResponse,
)


def test_capability_ready():

    probe = CapabilityProbe()

    response = ProviderResponse(
        provider="test",
        model="test",
        text="OK",
        success=True,
        latency=1.0,
    )

    result = probe._classify(
        response,
        1.0,
    )

    assert result.operational == "READY"


def test_capability_quota():

    probe = CapabilityProbe()

    response = ProviderResponse(
        provider="openai",
        model="gpt-5",
        text="",
        success=False,
        latency=1.0,
        error=(
            "Error code: 429 "
            "insufficient_quota "
            "credit_balance_exhausted"
        ),
    )

    result = probe._classify(
        response,
        1.0,
    )

    print(
        "\nOPENAI CAPABILITY:",
        result,
    )

    assert result.operational == "QUOTA_EXCEEDED"


def test_capability_auth():

    probe = CapabilityProbe()

    response = ProviderResponse(
        provider="test",
        model="test",
        text="",
        success=False,
        latency=1.0,
        error="401 Unauthorized",
    )

    result = probe._classify(
        response,
        1.0,
    )

    assert result.operational == "AUTH_ERROR"


def test_capability_offline():

    probe = CapabilityProbe()

    response = ProviderResponse(
        provider="lmstudio",
        model="",
        text="",
        success=False,
        latency=1.0,
        error=(
            "HTTPConnectionPool: "
            "Connection refused"
        ),
    )

    result = probe._classify(
        response,
        1.0,
    )

    assert result.operational == "OFFLINE"


def test_cooldown():

    cooldown = ProviderCooldown(
        default_seconds=60,
    )

    assert not cooldown.is_active(
        "openai"
    )

    cooldown.set(
        provider="openai",
        reason="QUOTA_EXCEEDED",
    )

    assert cooldown.is_active(
        "openai"
    )

    assert (
        cooldown.remaining_seconds(
            "openai"
        ) > 0
    )

    assert (
        cooldown.reason(
            "openai"
        )
        == "QUOTA_EXCEEDED"
    )

    cooldown.clear(
        "openai"
    )

    assert not cooldown.is_active(
        "openai"
    )
