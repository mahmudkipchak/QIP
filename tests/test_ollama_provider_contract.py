from backend.app.providers.ollama_provider import OllamaProvider


class FakeResponse:

    def __init__(self, data):
        self._data = data

    def raise_for_status(self):
        pass

    def json(self):
        return self._data


def test_ollama_accepts_clean_stopped_response(monkeypatch):

    def fake_post(*args, **kwargs):
        return FakeResponse(
            {
                "model": "qwen3:4b",
                "message": {
                    "role": "assistant",
                    "content": "Python is a programming language.",
                },
                "done": True,
                "done_reason": "stop",
            }
        )

    monkeypatch.setattr(
        "backend.app.providers.ollama_provider.requests.post",
        fake_post,
    )

    from backend.app.providers.provider_request import ProviderRequest

    provider = OllamaProvider()

    request = ProviderRequest(
        prompt="What is Python?",
        messages=[
            {
                "role": "user",
                "content": "What is Python?",
            }
        ],
        max_tokens=50,
        stream=False,
    )

    result = provider.chat(request)

    assert result.success is True
    assert result.text == "Python is a programming language."


def test_ollama_rejects_length_terminated_response(monkeypatch):

    def fake_post(*args, **kwargs):
        return FakeResponse(
            {
                "model": "qwen3:4b",
                "message": {
                    "role": "assistant",
                    "content": (
                        "We are to answer What is Python? "
                        "Python is a high-level"
                    ),
                },
                "done": True,
                "done_reason": "length",
            }
        )

    monkeypatch.setattr(
        "backend.app.providers.ollama_provider.requests.post",
        fake_post,
    )

    from backend.app.providers.provider_request import ProviderRequest

    provider = OllamaProvider()

    request = ProviderRequest(
        prompt="What is Python?",
        messages=[
            {
                "role": "user",
                "content": "What is Python?",
            }
        ],
        max_tokens=50,
        stream=False,
    )

    result = provider.chat(request)

    assert result.success is False
    assert result.text == ""
    assert "done_reason=length" in result.error


def test_ollama_rejects_empty_content(monkeypatch):

    def fake_post(*args, **kwargs):
        return FakeResponse(
            {
                "model": "qwen3:4b",
                "message": {
                    "role": "assistant",
                    "content": "",
                },
                "done": True,
                "done_reason": "stop",
            }
        )

    monkeypatch.setattr(
        "backend.app.providers.ollama_provider.requests.post",
        fake_post,
    )

    from backend.app.providers.provider_request import ProviderRequest

    provider = OllamaProvider()

    request = ProviderRequest(
        prompt="What is Python?",
        messages=[
            {
                "role": "user",
                "content": "What is Python?",
            }
        ],
        max_tokens=50,
        stream=False,
    )

    result = provider.chat(request)

    assert result.success is False
    assert result.text == ""
