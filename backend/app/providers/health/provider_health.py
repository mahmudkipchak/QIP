from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from time import perf_counter

import requests

from backend.app.core.config import settings
from backend.app.providers.provider_manager import provider_manager


@dataclass(slots=True)
class ProviderHealth:
    provider: str
    status: str
    latency: float = 0.0
    detail: str = ""
    models: list[str] | None = None

    @property
    def available(self) -> bool:
        return self.status == "ONLINE"


class ProviderHealthChecker:

    TIMEOUT = 5

    def check_all(self) -> list[ProviderHealth]:

        providers = provider_manager.list_providers()

        if not providers:
            return []

        results: list[ProviderHealth] = []

        with ThreadPoolExecutor(
            max_workers=min(8, len(providers))
        ) as executor:

            futures = {
                executor.submit(
                    self.check,
                    provider_name,
                ): provider_name
                for provider_name in providers
            }

            for future in as_completed(futures):

                provider_name = futures[future]

                try:
                    results.append(
                        future.result()
                    )

                except Exception as exc:

                    results.append(
                        ProviderHealth(
                            provider=provider_name,
                            status="ERROR",
                            detail=str(exc),
                        )
                    )

        order = {
            name: index
            for index, name in enumerate(providers)
        }

        results.sort(
            key=lambda item: order.get(
                item.provider,
                999,
            )
        )

        return results

    def check(
        self,
        provider_name: str,
    ) -> ProviderHealth:

        if provider_name == "ollama":
            return self._check_ollama()

        if provider_name == "lmstudio":
            return self._check_lmstudio()

        if provider_name == "openai":
            return self._check_openai()

        if provider_name == "gemini":
            return self._check_gemini()

        if provider_name == "claude":
            return self._check_claude()

        return ProviderHealth(
            provider=provider_name,
            status="ERROR",
            detail="Unknown provider.",
        )

    def _check_ollama(self) -> ProviderHealth:

        started = perf_counter()

        try:

            response = requests.get(
                f"{settings.OLLAMA_URL}/api/tags",
                timeout=self.TIMEOUT,
            )

            latency = perf_counter() - started

            if response.status_code != 200:

                return ProviderHealth(
                    provider="ollama",
                    status="ERROR",
                    latency=latency,
                    detail=f"HTTP {response.status_code}",
                )

            data = response.json()

            models = [
                model.get("name", "")
                for model in data.get("models", [])
                if model.get("name")
            ]

            return ProviderHealth(
                provider="ollama",
                status="ONLINE",
                latency=latency,
                detail="Ollama API is reachable.",
                models=models,
            )

        except requests.RequestException as exc:

            return ProviderHealth(
                provider="ollama",
                status="OFFLINE",
                latency=perf_counter() - started,
                detail=str(exc),
            )

        except Exception as exc:

            return ProviderHealth(
                provider="ollama",
                status="ERROR",
                latency=perf_counter() - started,
                detail=str(exc),
            )

    def _check_lmstudio(self) -> ProviderHealth:

        started = perf_counter()

        try:

            response = requests.get(
                f"{settings.LMSTUDIO_URL}/models",
                timeout=self.TIMEOUT,
            )

            latency = perf_counter() - started

            if response.status_code != 200:

                return ProviderHealth(
                    provider="lmstudio",
                    status="ERROR",
                    latency=latency,
                    detail=f"HTTP {response.status_code}",
                )

            data = response.json()

            models = [
                model.get("id", "")
                for model in data.get("data", [])
                if model.get("id")
            ]

            if not models:
                return ProviderHealth(
                    provider="lmstudio",
                    status="MODEL_NOT_LOADED",
                    latency=latency,
                    detail="LM Studio API is reachable, but no model is loaded.",
                    models=models,
                )

            return ProviderHealth(
                provider="lmstudio",
                status="ONLINE",
                latency=latency,
                detail="LM Studio API is reachable.",
                models=models,
            )

        except requests.RequestException as exc:

            return ProviderHealth(
                provider="lmstudio",
                status="OFFLINE",
                latency=perf_counter() - started,
                detail=str(exc),
            )

        except Exception as exc:

            return ProviderHealth(
                provider="lmstudio",
                status="ERROR",
                latency=perf_counter() - started,
                detail=str(exc),
            )

    def _check_openai(self) -> ProviderHealth:

        if not settings.OPENAI_API_KEY:

            return ProviderHealth(
                provider="openai",
                status="NO_KEY",
                detail="OPENAI_API_KEY is not configured.",
            )

        started = perf_counter()

        try:

            response = requests.get(
                "https://api.openai.com/v1/models",
                headers={
                    "Authorization": (
                        f"Bearer {settings.OPENAI_API_KEY}"
                    )
                },
                timeout=self.TIMEOUT,
            )

            latency = perf_counter() - started

            if response.status_code == 200:

                data = response.json()

                models = [
                    model.get("id", "")
                    for model in data.get("data", [])
                    if model.get("id")
                ]

                return ProviderHealth(
                    provider="openai",
                    status="ONLINE",
                    latency=latency,
                    detail="OpenAI API is reachable.",
                    models=models,
                )

            if response.status_code == 401:

                return ProviderHealth(
                    provider="openai",
                    status="AUTH_ERROR",
                    latency=latency,
                    detail="OpenAI API key was rejected.",
                )

            if response.status_code == 429:

                return ProviderHealth(
                    provider="openai",
                    status="QUOTA",
                    latency=latency,
                    detail=response.text[:500],
                )

            return ProviderHealth(
                provider="openai",
                status="ERROR",
                latency=latency,
                detail=f"HTTP {response.status_code}",
            )

        except requests.RequestException as exc:

            return ProviderHealth(
                provider="openai",
                status="OFFLINE",
                latency=perf_counter() - started,
                detail=str(exc),
            )

        except Exception as exc:

            return ProviderHealth(
                provider="openai",
                status="ERROR",
                latency=perf_counter() - started,
                detail=str(exc),
            )

    def _check_gemini(self) -> ProviderHealth:

        if not settings.GEMINI_API_KEY:

            return ProviderHealth(
                provider="gemini",
                status="NO_KEY",
                detail="GEMINI_API_KEY is not configured.",
            )

        started = perf_counter()

        try:

            response = requests.get(
                "https://generativelanguage.googleapis.com/v1beta/models",
                params={
                    "key": settings.GEMINI_API_KEY,
                },
                timeout=self.TIMEOUT,
            )

            latency = perf_counter() - started

            if response.status_code == 200:

                data = response.json()

                models = [
                    model.get("name", "")
                    for model in data.get("models", [])
                    if model.get("name")
                ]

                return ProviderHealth(
                    provider="gemini",
                    status="ONLINE",
                    latency=latency,
                    detail="Gemini API is reachable.",
                    models=models,
                )

            if response.status_code in (401, 403):

                return ProviderHealth(
                    provider="gemini",
                    status="AUTH_ERROR",
                    latency=latency,
                    detail=response.text[:500],
                )

            if response.status_code == 429:

                return ProviderHealth(
                    provider="gemini",
                    status="QUOTA",
                    latency=latency,
                    detail=response.text[:500],
                )

            return ProviderHealth(
                provider="gemini",
                status="ERROR",
                latency=latency,
                detail=f"HTTP {response.status_code}",
            )

        except requests.RequestException as exc:

            return ProviderHealth(
                provider="gemini",
                status="OFFLINE",
                latency=perf_counter() - started,
                detail=str(exc),
            )

        except Exception as exc:

            return ProviderHealth(
                provider="gemini",
                status="ERROR",
                latency=perf_counter() - started,
                detail=str(exc),
            )

    def _check_claude(self) -> ProviderHealth:

        if not settings.ANTHROPIC_API_KEY:

            return ProviderHealth(
                provider="claude",
                status="NO_KEY",
                detail="ANTHROPIC_API_KEY is not configured.",
            )

        started = perf_counter()

        try:

            response = requests.get(
                "https://api.anthropic.com/v1/models",
                headers={
                    "x-api-key": settings.ANTHROPIC_API_KEY,
                    "anthropic-version": "2023-06-01",
                },
                timeout=self.TIMEOUT,
            )

            latency = perf_counter() - started

            if response.status_code == 200:

                data = response.json()

                models = [
                    model.get("id", "")
                    for model in data.get("data", [])
                    if model.get("id")
                ]

                return ProviderHealth(
                    provider="claude",
                    status="ONLINE",
                    latency=latency,
                    detail="Anthropic API is reachable.",
                    models=models,
                )

            if response.status_code in (401, 403):

                return ProviderHealth(
                    provider="claude",
                    status="AUTH_ERROR",
                    latency=latency,
                    detail=response.text[:500],
                )

            if response.status_code == 429:

                return ProviderHealth(
                    provider="claude",
                    status="QUOTA",
                    latency=latency,
                    detail=response.text[:500],
                )

            return ProviderHealth(
                provider="claude",
                status="ERROR",
                latency=latency,
                detail=f"HTTP {response.status_code}",
            )

        except requests.RequestException as exc:

            return ProviderHealth(
                provider="claude",
                status="OFFLINE",
                latency=perf_counter() - started,
                detail=str(exc),
            )

        except Exception as exc:

            return ProviderHealth(
                provider="claude",
                status="ERROR",
                latency=perf_counter() - started,
                detail=str(exc),
            )


provider_health_checker = ProviderHealthChecker()


