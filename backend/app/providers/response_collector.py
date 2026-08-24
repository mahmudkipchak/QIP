from backend.app.providers.provider_response import ProviderResponse


class ResponseCollector:
    """
    Collects provider responses.
    """

    def collect(
        self,
        responses: list[ProviderResponse],
    ) -> list[ProviderResponse]:

        return sorted(
            responses,
            key=lambda r: (
                not r.success,
                r.latency,
            ),
        )


response_collector = ResponseCollector()