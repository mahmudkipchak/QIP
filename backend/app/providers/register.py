from backend.app.providers.provider_manager import provider_manager


def _safe_register(
    module_name: str,
    object_name: str,
):

    try:

        module = __import__(
            module_name,
            fromlist=[object_name],
        )

        provider = getattr(
            module,
            object_name,
        )

        provider_manager.register(
            provider,
        )

        print(
            f"[Provider] Loaded: {provider.name}"
        )

    except Exception as e:

        print(
            f"[Provider] Skipped {module_name}: {e}"
        )


def register_providers():
    """
    Registers every available provider.
    """

    provider_manager.clear()

    providers = [

        (
            "backend.app.providers.ollama_provider",
            "ollama_provider",
        ),

        (
            "backend.app.providers.lmstudio_provider",
            "lmstudio_provider",
        ),

        (
            "backend.app.providers.gemini_provider",
            "gemini_provider",
        ),

        (
            "backend.app.providers.claude_provider",
            "claude_provider",
        ),

        (
            "backend.app.providers.openai_provider",
            "openai_provider",
        ),

    ]

    for module_name, object_name in providers:

        _safe_register(
            module_name,
            object_name,
        )