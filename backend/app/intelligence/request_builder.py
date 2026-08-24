from backend.app.providers.provider_request import ProviderRequest


class RequestBuilder:
    """
    Builds universal ProviderRequest objects.
    """

    def build(
        self,
        prompt: str,
        messages: list[dict[str, str]],
        **kwargs,
    ) -> ProviderRequest:

        return ProviderRequest(
            prompt=prompt,
            messages=messages,
            temperature=kwargs.get("temperature", 0.7),
            max_tokens=kwargs.get("max_tokens", 4096),
            tools=kwargs.get("tools", []),
            metadata=kwargs.get("metadata", {}),
            stream=kwargs.get("stream", False),
        )


request_builder = RequestBuilder()