from time import perf_counter

import anthropic

from backend.app.core.config import settings
from backend.app.providers.base_provider import BaseProvider
from backend.app.providers.provider_request import ProviderRequest
from backend.app.providers.provider_response import ProviderResponse


class ClaudeProvider(BaseProvider):

    def __init__(self):

        self.client = anthropic.Anthropic(
            api_key=settings.ANTHROPIC_API_KEY,
        timeout=settings.PROVIDER_TIMEOUT,
        )

    @property
    def name(self) -> str:
        return "claude"

    @property
    def priority(self) -> int:
        return 20

    @property
    def supports_tools(self) -> bool:
        return True

    def chat(
        self,
        request: ProviderRequest,
    ) -> ProviderResponse:

        started = perf_counter()

        message = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=request.max_tokens,
            temperature=request.temperature,
            messages=[
                {
                    "role": item["role"],
                    "content": item["content"],
                }
                for item in request.messages
                if item["role"] != "system"
            ],
            system="\n".join(
                item["content"]
                for item in request.messages
                if item["role"] == "system"
            ),
        )

        latency = perf_counter() - started

        text = ""

        if message.content:
            text = message.content[0].text

        return ProviderResponse(
            provider=self.name,
            model="claude-sonnet-4-20250514",
            text=text,
            success=True,
            latency=latency,
            input_tokens=message.usage.input_tokens,
            output_tokens=message.usage.output_tokens,
            finish_reason=message.stop_reason or "",
            confidence=1.0,
        )

    def embedding(
        self,
        text: str,
    ) -> list[float]:
        raise NotImplementedError()

    def available_models(
        self,
    ) -> list[str]:
        return [
            "claude-sonnet-4-20250514",
        ]


claude_provider = ClaudeProvider()
