from time import perf_counter

from openai import OpenAI

from backend.app.core.config import settings
from backend.app.providers.base_provider import BaseProvider
from backend.app.providers.provider_request import ProviderRequest
from backend.app.providers.provider_response import ProviderResponse


class OpenAIProvider(BaseProvider):

    def __init__(self):

        self.client = OpenAI(
            api_key=settings.OPENAI_API_KEY,
        timeout=settings.PROVIDER_TIMEOUT,
        )

    @property
    def name(self) -> str:
        return "openai"

    @property
    def priority(self) -> int:
        return 10

    @property
    def is_local(self) -> bool:
        return False

    @property
    def is_free(self) -> bool:
        return False

    @property
    def supports_images(self) -> bool:
        return True

    @property
    def supports_tools(self) -> bool:
        return True

    def chat(
        self,
        request: ProviderRequest,
    ) -> ProviderResponse:

        started = perf_counter()

        response = self.client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=request.messages,
            temperature=request.temperature,
            max_completion_tokens=request.max_tokens,
        )

        latency = perf_counter() - started

        text = response.choices[0].message.content or ""

        return ProviderResponse(
            provider=self.name,
            model=settings.OPENAI_MODEL,
            text=text,
            success=True,
            latency=latency,
            input_tokens=getattr(response.usage, "prompt_tokens", 0),
            output_tokens=getattr(response.usage, "completion_tokens", 0),
            finish_reason=response.choices[0].finish_reason or "",
            confidence=1.0,
        )

    def embedding(
        self,
        text: str,
    ) -> list[float]:
        raise NotImplementedError(
            "QIP uses local embeddings."
        )

    def available_models(
        self,
    ) -> list[str]:

        return [
            "gpt-5",
            "gpt-5-mini",
            "gpt-4.1",
            "gpt-4o",
        ]


openai_provider = OpenAIProvider()
