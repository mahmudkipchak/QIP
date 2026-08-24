import time

from backend.app.providers.multi_provider_executor import (
    multi_provider_executor,
)
from backend.app.providers.provider_response import (
    ProviderResponse,
)


class FakeProvider:

    def __init__(
        self,
        name,
        response=None,
        delay=0.0,
    ):
        self.name = name
        self._response = response
        self._delay = delay

    def chat(self, request):

        if self._delay:
            time.sleep(self._delay)

        return self._response


def test_executor_does_not_wait_for_slow_provider(
    monkeypatch,
):

    fast_response = ProviderResponse(
        provider="fast",
        model="test-model",
        text="Fast response.",
        success=True,
        latency=0.01,
        confidence=1.0,
    )

    providers = {
        "fast": FakeProvider(
            name="fast",
            response=fast_response,
        ),
        "slow": FakeProvider(
            name="slow",
            response=ProviderResponse(
                provider="slow",
                model="test-model",
                text="Slow response.",
                success=True,
                latency=2.0,
                confidence=1.0,
            ),
            delay=2.0,
        ),
    }

    monkeypatch.setattr(
        multi_provider_executor,
        "_select_usable",
        lambda selected: selected,
    )

    monkeypatch.setattr(
        multi_provider_executor,
        "_apply_success_state",
        lambda response: None,
    )

    monkeypatch.setattr(
        multi_provider_executor,
        "_apply_failure_state",
        lambda provider_name, error: None,
    )

    monkeypatch.setattr(
        "backend.app.providers.multi_provider_executor.provider_manager.get",
        lambda provider_name: providers[provider_name],
    )

    original_timeout = multi_provider_executor.EXECUTION_TIMEOUT
    multi_provider_executor.EXECUTION_TIMEOUT = 0.5

    started = time.perf_counter()

    result = multi_provider_executor.execute(
        ["slow", "fast"],
        request=None,
    )

    elapsed = time.perf_counter() - started

    successful = [
        item
        for item in result
        if item.success
    ]

    assert any(
        item.provider == "fast"
        for item in successful
    )

    assert elapsed < 1.0

    assert any(
        item.provider == "slow"
        and item.success is False
        and "deadline" in (item.error or "").lower()
        for item in result
    )

    multi_provider_executor.EXECUTION_TIMEOUT = original_timeout

