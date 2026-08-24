from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter

from backend.app.providers.provider_manager import provider_manager
from backend.app.providers.provider_request import ProviderRequest
from backend.app.providers.provider_response import ProviderResponse


@dataclass(slots=True)
class CapabilityResult:
    provider: str
    operational: str
    latency: float = 0.0
    detail: str = ""
    model: str = ""


class CapabilityProbe:

    PROBE_PROMPT = "Reply with exactly: OK"

    def probe(
        self,
        provider_name: str,
    ) -> CapabilityResult:

        if not provider_manager.exists(
            provider_name
        ):
            return CapabilityResult(
                provider=provider_name,
                operational="NOT_REGISTERED",
                detail="Provider is not registered.",
            )

        provider = provider_manager.get(
            provider_name
        )

        request = ProviderRequest(
            prompt=self.PROBE_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": self.PROBE_PROMPT,
                }
            ],
            temperature=0.0,
            max_tokens=5,
            stream=False,
        )

        started = perf_counter()

        try:

            response = provider.chat(
                request
            )

            latency = perf_counter() - started

            return self._classify(
                response,
                latency,
            )

        except Exception as exc:

            latency = perf_counter() - started

            return CapabilityResult(
                provider=provider_name,
                operational=self._classify_exception(
                    exc
                ),
                latency=latency,
                detail=str(exc),
            )

    def _classify(
        self,
        response: ProviderResponse,
        latency: float,
    ) -> CapabilityResult:

        if response.success and response.text.strip():

            return CapabilityResult(
                provider=response.provider,
                operational="READY",
                latency=latency,
                detail="Capability probe succeeded.",
                model=response.model,
            )

        error = (
            response.error
            or "Provider returned an unsuccessful response."
        )

        return CapabilityResult(
            provider=response.provider,
            operational=self._classify_error(
                error
            ),
            latency=latency,
            detail=error,
            model=response.model,
        )

    def _classify_error(
        self,
        error: str,
    ) -> str:

        text = error.lower()

        if (
            "no models loaded" in text
            or "no model loaded" in text
            or "model not loaded" in text
        ):
            return "MODEL_NOT_LOADED"

        if (
            "insufficient_quota" in text
            or "quota" in text
            or "credit_balance_exhausted" in text
        ):
            return "QUOTA_EXCEEDED"

        if (
            "401" in text
            or "403" in text
            or "unauthorized" in text
            or "authentication" in text
            or "api key" in text
            or "authentication_error" in text
        ):
            return "AUTH_ERROR"

        # A request that exceeded its execution deadline
        # is different from a provider being offline.
        if (
            "timed out" in text
            or "timeout" in text
            or "deadline" in text
        ):
            return "TIMEOUT"

        if "429" in text:
            return "QUOTA_EXCEEDED"

        if (
            "connection" in text
            or "connection refused" in text
            or "connecterror" in text
        ):
            return "OFFLINE"

        return "ERROR"
    def _classify_exception(
        self,
        exc: Exception,
    ) -> str:

        return self._classify_error(
            str(exc)
        )


capability_probe = CapabilityProbe()



