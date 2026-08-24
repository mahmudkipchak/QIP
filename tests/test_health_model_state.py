import pytest

from backend.app.providers.health.capability_probe import capability_probe
from backend.app.providers.health.operational_state import (
    OperationalState,
    ProviderOperationalStateManager,
)
from backend.app.providers.health.provider_health import (
    ProviderHealth,
    provider_health_checker,
)
from backend.app.providers.lmstudio_provider import (
    lmstudio_provider,
)
from backend.app.providers.provider_response import ProviderResponse


def test_lmstudio_empty_models_is_not_online(monkeypatch):
    class FakeResponse:
        status_code = 200

        def json(self):
            return {"data": []}

    monkeypatch.setattr(
        "backend.app.providers.health.provider_health.requests.get",
        lambda *args, **kwargs: FakeResponse(),
    )

    result = provider_health_checker._check_lmstudio()

    assert result.provider == "lmstudio"
    assert result.models == []
    assert result.status == "MODEL_NOT_LOADED"


def test_model_not_loaded_maps_to_operational_state():
    health = ProviderHealth(
        provider="lmstudio",
        status="MODEL_NOT_LOADED",
        latency=0.1,
        detail="No models loaded.",
        models=[],
    )

    manager = ProviderOperationalStateManager()
    state = manager.from_health(health)

    assert state.provider == "lmstudio"
    assert state.connectivity == "ONLINE"
    assert state.operational == OperationalState.MODEL_NOT_LOADED
    assert state.usable is False


def test_capability_probe_classifies_model_not_loaded():
    result = capability_probe._classify_error(
        "No models loaded. Please load a model in the developer page."
    )

    assert result == "MODEL_NOT_LOADED"


def test_lmstudio_chat_isolates_model_not_loaded_failure(monkeypatch):
    class FakeCompletions:
        def create(self, **kwargs):
            raise RuntimeError(
                "No models loaded. Please load a model."
            )

    class FakeChat:
        completions = FakeCompletions()

    class FakeClient:
        chat = FakeChat()

    monkeypatch.setattr(
        lmstudio_provider,
        "client",
        FakeClient(),
    )

    from backend.app.providers.provider_request import ProviderRequest

    request = ProviderRequest(
        prompt="Reply with OK",
        messages=[
            {
                "role": "user",
                "content": "Reply with OK",
            }
        ],
        temperature=0.0,
        max_tokens=5,
        stream=False,
    )

    response = lmstudio_provider.chat(request)

    assert isinstance(response, ProviderResponse)
    assert response.success is False
    assert response.error is not None
    assert "No models loaded" in response.error



