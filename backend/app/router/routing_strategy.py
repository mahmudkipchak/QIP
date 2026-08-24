from backend.app.router.request_analyzer import request_analyzer
from backend.app.router.provider_selector import provider_selector


class RoutingStrategy:
    """
    Combines request analysis and provider selection.
    """

    def route(self, prompt: str) -> dict:

        request_type = request_analyzer.analyze(prompt)

        provider = provider_selector.select(request_type)

        return {
            "request_type": request_type.value,
            "provider": provider,
        }


routing_strategy = RoutingStrategy()