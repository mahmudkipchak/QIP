from time import perf_counter

from openai import OpenAI

from backend.app.core.config import settings
from backend.app.providers.base_provider import BaseProvider
from backend.app.providers.provider_request import ProviderRequest
from backend.app.providers.provider_response import ProviderResponse


class LMStudioProvider(BaseProvider):

    def __init__(self):

        self.client = OpenAI(
            base_url=settings.LMSTUDIO_URL,
            api_key="lm-studio",
        timeout=settings.LOCAL_PROVIDER_TIMEOUT,
        )

    @property
    def name(self) -> str:
        return "lmstudio"

    @property
    def priority(self) -> int:
        return 2

    @property
    def is_local(self) -> bool:
        return True

    @property
    def is_free(self) -> bool:
        return True

    @property
    def supports_images(self) -> bool:
        return True

    @property
    def supports_tools(self) -> bool:
        return False

    def chat(
        self,
        request: ProviderRequest,
    ) -> ProviderResponse:

        started = perf_counter()

        model = request.metadata.get(
            "model",
            settings.LMSTUDIO_MODEL,
        )

        try:

            response = self.client.chat.completions.create(
                model=model,
                messages=request.messages,
                temperature=request.temperature,
                max_completion_tokens=request.max_tokens,
            )

            latency = perf_counter() - started

            text = response.choices[0].message.content or ""

            return ProviderResponse(
                provider=self.name,
                model=model,
                text=text,
                success=True,
                latency=latency,
                input_tokens=getattr(
                    response.usage,
                    "prompt_tokens",
                    0,
                ),
                output_tokens=getattr(
                    response.usage,
                    "completion_tokens",
                    0,
                ),
                finish_reason=(
                    response.choices[0].finish_reason
                    or ""
                ),
                confidence=1.0,
            )

        except Exception as exc:

            latency = perf_counter() - started

            return ProviderResponse(
                provider=self.name,
                model=model,
                text="",
                success=False,
                latency=latency,
                confidence=0.0,
                error=str(exc),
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
            settings.LMSTUDIO_MODEL,
        ]


lmstudio_provider = LMStudioProvider()

