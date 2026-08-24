from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from backend.app.providers.health.provider_health import (
    ProviderHealth,
    provider_health_checker,
)


class OperationalState(StrEnum):
    READY = "READY"
    OFFLINE = "OFFLINE"
    QUOTA_EXCEEDED = "QUOTA_EXCEEDED"
    AUTH_ERROR = "AUTH_ERROR"
    NOT_CONFIGURED = "NOT_CONFIGURED"
    MODEL_NOT_LOADED = "MODEL_NOT_LOADED"
    ERROR = "ERROR"
    UNKNOWN = "UNKNOWN"


@dataclass(slots=True)
class ProviderOperationalState:
    provider: str
    connectivity: str
    operational: OperationalState
    latency: float = 0.0
    detail: str = ""
    models: list[str] | None = None

    @property
    def usable(self) -> bool:
        return self.operational == OperationalState.READY


class ProviderOperationalStateManager:

    def from_health(
        self,
        health: ProviderHealth,
    ) -> ProviderOperationalState:

        if health.status == "ONLINE":
            return ProviderOperationalState(
                provider=health.provider,
                connectivity="ONLINE",
                operational=OperationalState.READY,
                latency=health.latency,
                detail=health.detail,
                models=health.models,
            )

        if health.status == "OFFLINE":
            return ProviderOperationalState(
                provider=health.provider,
                connectivity="OFFLINE",
                operational=OperationalState.OFFLINE,
                latency=health.latency,
                detail=health.detail,
                models=health.models,
            )

        if health.status == "NO_KEY":
            return ProviderOperationalState(
                provider=health.provider,
                connectivity="NOT_CONFIGURED",
                operational=OperationalState.NOT_CONFIGURED,
                latency=health.latency,
                detail=health.detail,
                models=health.models,
            )

        if health.status == "AUTH_ERROR":
            return ProviderOperationalState(
                provider=health.provider,
                connectivity="ONLINE",
                operational=OperationalState.AUTH_ERROR,
                latency=health.latency,
                detail=health.detail,
                models=health.models,
            )

        if health.status == "MODEL_NOT_LOADED":
            return ProviderOperationalState(
                provider=health.provider,
                connectivity="ONLINE",
                operational=OperationalState.MODEL_NOT_LOADED,
                latency=health.latency,
                detail=health.detail,
                models=health.models,
            )

        if health.status == "QUOTA":
            return ProviderOperationalState(
                provider=health.provider,
                connectivity="ONLINE",
                operational=OperationalState.QUOTA_EXCEEDED,
                latency=health.latency,
                detail=health.detail,
                models=health.models,
            )

        return ProviderOperationalState(
            provider=health.provider,
            connectivity=health.status,
            operational=OperationalState.ERROR,
            latency=health.latency,
            detail=health.detail,
            models=health.models,
        )

    def check_all(
        self,
    ) -> list[ProviderOperationalState]:

        health_results = provider_health_checker.check_all()

        return [
            self.from_health(health)
            for health in health_results
        ]

    def usable_providers(
        self,
        states: list[ProviderOperationalState],
    ) -> list[str]:

        return [
            state.provider
            for state in states
            if state.usable
        ]


provider_operational_state_manager = ProviderOperationalStateManager()
