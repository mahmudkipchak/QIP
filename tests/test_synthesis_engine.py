from backend.app.providers.provider_request import ProviderRequest
from backend.app.providers.provider_response import ProviderResponse
from backend.app.providers.synthesis_engine import SynthesisEngine


class FakeProvider:

    name = "synthesizer"

    def chat(self, request: ProviderRequest) -> ProviderResponse:

        assert "Answer A" in request.prompt
        assert "Answer B" in request.prompt
        assert "Synthesize" in request.prompt

        return ProviderResponse(
            provider="synthesizer",
            model="test-model",
            text="Combined final answer.",
            success=True,
            latency=0.1,
            confidence=0.9,
        )


def test_synthesis_engine_combines_provider_responses(monkeypatch):

    fake_provider = FakeProvider()

    monkeypatch.setattr(
        "backend.app.providers.synthesis_engine.provider_manager.get",
        lambda name: fake_provider,
    )

    responses = [
        ProviderResponse(
            provider="ollama",
            model="test",
            text="Answer A",
            success=True,
            latency=1.0,
        ),
        ProviderResponse(
            provider="gemini",
            model="test",
            text="Answer B",
            success=True,
            latency=1.5,
        ),
    ]

    result = SynthesisEngine().synthesize(
        responses=responses,
        synthesizer="synthesizer",
    )

    assert result.success is True
    assert result.text == "Combined final answer."
    assert result.provider == "synthesizer"

def test_synthesis_engine_handles_empty_responses():
    result = SynthesisEngine().synthesize(
        responses=[],
        synthesizer="synthesizer",
    )

    assert result.success is False
    assert result.provider == "synthesizer"
    assert result.text == ""
    assert result.confidence == 0.0
    assert result.error == "No responses available for synthesis."
