from backend.app.core.kernel import kernel
from backend.app.providers.provider_manager import provider_manager


def test_provider_registration():
    kernel.start()

    providers = provider_manager.list_providers()

    assert "ollama" in providers
    assert "openai" in providers
    assert "claude" in providers
    assert "gemini" in providers
    assert "lmstudio" in providers


def test_provider_exists():
    kernel.start()

    assert provider_manager.exists("ollama")
    assert provider_manager.exists("openai")
    assert provider_manager.exists("claude")
    assert provider_manager.exists("gemini")
    assert provider_manager.exists("lmstudio")


def test_provider_get():
    kernel.start()

    provider = provider_manager.get("ollama")

    assert provider is not None
    assert provider.name == "ollama"