from backend.app.router.request_analyzer import RequestType


class ProviderSelector:
    """
    Selects the best AI provider for a request.
    """

    def select(self, request_type: RequestType) -> str:

        mapping = {
            RequestType.CHAT: "openai",
            RequestType.KNOWLEDGE: "claude",
            RequestType.CODE: "openai",
            RequestType.IMAGE: "openai",
            RequestType.SEARCH: "gemini",
            RequestType.REASONING: "claude",
        }

        return mapping.get(request_type, "openai")


provider_selector = ProviderSelector()