from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from threading import Lock

from backend.app.providers.health.capability_probe import (
    capability_probe,
)

from backend.app.providers.health.provider_cooldown import (
    provider_cooldown,
)

from backend.app.providers.provider_manager import (
    provider_manager,
)


class ProviderRecoveryManager:
    """
    Automatically recovers providers after cooldown.

    Recovery runs asynchronously so normal QIP requests
    are not blocked by recovery probes.
    """

    MAX_WORKERS = 4

    COOLDOWN_SECONDS = {
        "QUOTA_EXCEEDED": 300,
        "AUTH_ERROR": 1800,
        "OFFLINE": 60,
        "ERROR": 120,
    }

    def __init__(self):

        self._executor = ThreadPoolExecutor(
            max_workers=self.MAX_WORKERS,
            thread_name_prefix="qip-recovery",
        )

        self._lock = Lock()

        self._in_progress: set[str] = set()

    def schedule_expired_recovery(
        self,
    ) -> list[str]:

        expired = (
            provider_cooldown.expired_providers()
        )

        scheduled: list[str] = []

        for provider_name in expired:

            if not provider_manager.exists(
                provider_name
            ):

                provider_cooldown.clear(
                    provider_name
                )

                continue

            with self._lock:

                if provider_name in self._in_progress:
                    continue

                self._in_progress.add(
                    provider_name
                )

            self._executor.submit(
                self._recover,
                provider_name,
            )

            scheduled.append(
                provider_name
            )

        return scheduled

    def _recover(
        self,
        provider_name: str,
    ) -> None:

        try:

            result = capability_probe.probe(
                provider_name
            )

            if result.operational == "READY":

                provider_manager.mark_ready(
                    provider_name=provider_name,
                    detail=(
                        "Provider recovered "
                        "successfully."
                    ),
                )

                provider_cooldown.clear(
                    provider_name
                )

                return

            provider_manager.mark_unavailable(
                provider_name=provider_name,
                operational=result.operational,
                detail=result.detail,
            )

            seconds = self.COOLDOWN_SECONDS.get(
                result.operational,
                self.COOLDOWN_SECONDS["ERROR"],
            )

            provider_cooldown.set(
                provider=provider_name,
                reason=result.operational,
                seconds=seconds,
            )

        except Exception as exc:

            error = str(exc)

            provider_manager.mark_unavailable(
                provider_name=provider_name,
                operational="ERROR",
                detail=error,
            )

            provider_cooldown.set(
                provider=provider_name,
                reason="ERROR",
                seconds=self.COOLDOWN_SECONDS["ERROR"],
            )

        finally:

            with self._lock:

                self._in_progress.discard(
                    provider_name
                )

    def shutdown(
        self,
    ) -> None:

        self._executor.shutdown(
            wait=False,
            cancel_futures=True,
        )


provider_recovery_manager = (
    ProviderRecoveryManager()
)
