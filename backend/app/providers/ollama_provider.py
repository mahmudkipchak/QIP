from time import perf_counter

import requests

from backend.app.core.config import settings
from backend.app.providers.base_provider import BaseProvider
from backend.app.providers.provider_request import ProviderRequest
from backend.app.providers.provider_response import ProviderResponse


class OllamaProvider(BaseProvider):

    @property
    def name(self) -> str:
        return "ollama"

    @property
    def priority(self) -> int:
        return 1

    @property
    def is_local(self) -> bool:
        return True

    @property
    def is_free(self) -> bool:
        return True

    @property
    def supports_images(self) -> bool:
        return False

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
            "qwen2.5:3b",
        )

        options = {}

        if request.temperature is not None:
            options["temperature"] = request.temperature

        if request.max_tokens:
            options["num_predict"] = request.max_tokens

        response = requests.post(
            f"{settings.OLLAMA_URL}/api/chat",
            json={
                "model": model,
                "messages": request.messages,
                "stream": request.stream,
                "think": False,
                "options": options,
            },
            timeout=settings.LOCAL_PROVIDER_TIMEOUT,
        )

        response.raise_for_status()

        data = response.json()

        message = data.get("message") or {}

        text = (
            message.get("content")
            or ""
        ).strip()

        done_reason = data.get(
            "done_reason",
            "",
        )

        latency = perf_counter() - started

        if done_reason == "length":
            return ProviderResponse(
                provider=self.name,
                model=data.get(
                    "model",
                    model,
                ),
                text="",
                success=False,
                latency=latency,
                confidence=0.0,
                finish_reason=done_reason,
                error=(
                    "Ollama response was truncated "
                    "because generation reached the "
                    "token limit. "
                    f"done_reason={done_reason}."
                ),
            )

        if not text:
            return ProviderResponse(
                provider=self.name,
                model=data.get(
                    "model",
                    model,
                ),
                text="",
                success=False,
                latency=latency,
                confidence=0.0,
                finish_reason=done_reason,
                error=(
                    "Ollama returned no final content. "
                    f"done_reason={done_reason}."
                ),
            )

        return ProviderResponse(
            provider=self.name,
            model=data.get(
                "model",
                model,
            ),
            text=text,
            success=True,
            latency=latency,
            confidence=1.0,
            finish_reason=done_reason,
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
            "qwen2.5:3b",
            "llama3.1:8b",
        ]


ollama_provider = OllamaProvider()


