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
        error=None,
    ):
        self.name = name
        self._response = response
        self._error = error

    def chat(self, request):

        if self._error:
            raise RuntimeError(self._error)

        return self._response


def test_executor_isolates_failed_provider(
    monkeypatch,
):

    good_response = ProviderResponse(
        provider="good",
        model="test-model",
        text="Python is a programming language.",
        success=True,
        latency=0.1,
        confidence=1.0,
    )

    good_provider = FakeProvider(
        name="good",
        response=good_response,
    )

    bad_provider = FakeProvider(
        name="bad",
        error="Simulated provider failure.",
    )

    providers = {
        "good": good_provider,
        "bad": bad_provider,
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

    result = multi_provider_executor.execute(
        ["bad", "good"],
        request=None,
    )

    assert len(result) == 2

    failed = next(
        item
        for item in result
        if item.provider == "bad"
    )

    successful = next(
        item
        for item in result
        if item.provider == "good"
    )

    assert failed.success is False
    assert "Simulated provider failure." in (
        failed.error or ""
    )

    assert successful.success is True
    assert successful.text == (
        "Python is a programming language."
    )
