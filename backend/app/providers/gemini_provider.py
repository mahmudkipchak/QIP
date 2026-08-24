from time import perf_counter

from google import genai
from google.genai import types

from backend.app.core.config import settings
from backend.app.providers.base_provider import BaseProvider
from backend.app.providers.provider_request import ProviderRequest
from backend.app.providers.provider_response import ProviderResponse


class GeminiProvider(BaseProvider):

    def __init__(self):

        self.client = None

        if settings.GEMINI_API_KEY:

            self.client = genai.Client(
                api_key=settings.GEMINI_API_KEY,
            http_options=types.HttpOptions(
                timeout=int(
                    settings.PROVIDER_TIMEOUT * 1000
                )
            ),
            )

    @property
    def name(self) -> str:
        return "gemini"

    @property
    def priority(self) -> int:
        return 20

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

        if self.client is None:

            return ProviderResponse(
                provider=self.name,
                model="gemini-2.5-pro",
                text="",
                success=False,
                latency=0.0,
                confidence=0.0,
                error="Gemini API key is not configured.",
            )

        started = perf_counter()

        prompt = "\n".join(
            message["content"]
            for message in request.messages
        )

        try:

            response = self.client.models.generate_content(
                model="gemini-2.5-pro",
                contents=prompt,
            )

            latency = perf_counter() - started

            return ProviderResponse(
                provider=self.name,
                model="gemini-2.5-pro",
                text=response.text or "",
                success=True,
                latency=latency,
                confidence=1.0,
            )

        except Exception as e:

            latency = perf_counter() - started

            return ProviderResponse(
                provider=self.name,
                model="gemini-2.5-pro",
                text="",
                success=False,
                latency=latency,
                confidence=0.0,
                error=str(e),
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
            "gemini-2.5-pro",
            "gemini-2.5-flash",
            "gemini-2.0-flash",
        ]


gemini_provider = GeminiProvider()

