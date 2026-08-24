from concurrent.futures import (
    ThreadPoolExecutor,
    as_completed,
    TimeoutError,
)
from time import perf_counter

from backend.app.core.config import settings

from backend.app.providers.provider_manager import (
    provider_manager,
)

from backend.app.providers.provider_request import (
    ProviderRequest,
)

from backend.app.providers.provider_response import (
    ProviderResponse,
)

from backend.app.providers.health.capability_probe import (
    capability_probe,
)

from backend.app.providers.health.provider_cooldown import (
    provider_cooldown,
)


class MultiProviderExecutor:
    """
    Executes selected providers in parallel.

    Provider transport timeouts and QIP execution deadlines
    are deliberately separated.

    A slow provider must never block the QIP request after
    the executor deadline expires.
    """

    MAX_WORKERS = 8

    # Maximum time QIP waits for the selected provider set.
    EXECUTION_TIMEOUT = 30.0

    COOLDOWN_SECONDS = {
        "QUOTA_EXCEEDED": 300,
        "AUTH_ERROR": 1800,
        "OFFLINE": 60,
        "ERROR": 120,
        "TIMEOUT": 120,
    }

    def _ensure_operational_state(
        self,
    ) -> None:

        if not provider_manager._operational_states:
            provider_manager.refresh_operational_states()

    def _select_usable(
        self,
        providers: list[str],
    ) -> list[str]:

        self._ensure_operational_state()

        provider_manager.trigger_recovery()

        selected: list[str] = []

        for provider_name in providers:

            if not provider_manager.exists(
                provider_name
            ):
                continue

            if provider_manager.provider_is_usable(
                provider_name
            ):
                selected.append(
                    provider_name
                )

        return selected

    def _classify_error(
        self,
        error: str,
    ) -> str:

        return capability_probe._classify_error(
            error
        )

    def _apply_failure_state(
        self,
        provider_name: str,
        error: str,
    ) -> None:

        operational = self._classify_error(
            error
        )

        provider_manager.mark_unavailable(
            provider_name=provider_name,
            operational=operational,
            detail=error,
        )

        seconds = self.COOLDOWN_SECONDS.get(
            operational,
            self.COOLDOWN_SECONDS["ERROR"],
        )

        provider_cooldown.set(
            provider=provider_name,
            reason=operational,
            seconds=seconds,
        )

    def _apply_success_state(
        self,
        response: ProviderResponse,
    ) -> None:

        if response.success and response.text.strip():

            provider_manager.mark_ready(
                provider_name=response.provider,
                detail="Provider execution succeeded.",
            )

            provider_cooldown.clear(
                response.provider
            )

    def _execute_provider(
        self,
        provider_name: str,
        request: ProviderRequest,
    ) -> ProviderResponse:

        started = perf_counter()

        try:

            provider = provider_manager.get(
                provider_name,
            )

            response = provider.chat(
                request,
            )

            if response.success:
                return response

            error = (
                response.error
                or "Provider returned unsuccessful response."
            )

            return response

        except Exception as exc:

            error = str(exc)

            return ProviderResponse(
                provider=provider_name,
                model="",
                text="",
                success=False,
                latency=(
                    perf_counter()
                    - started
                ),
                confidence=0.0,
                error=error,
            )

    def _timeout_response(
        self,
        provider_name: str,
    ) -> ProviderResponse:

        return ProviderResponse(
            provider=provider_name,
            model="",
            text="",
            success=False,
            latency=self.EXECUTION_TIMEOUT,
            confidence=0.0,
            error=(
                "Provider execution exceeded "
                f"QIP deadline of {self.EXECUTION_TIMEOUT:.1f} seconds."
            ),
        )

    def execute(
        self,
        providers: list[str],
        request: ProviderRequest,
    ) -> list[ProviderResponse]:

        if not providers:
            return []

        usable = self._select_usable(
            providers
        )

        if not usable:
            return []

        executor = ThreadPoolExecutor(
            max_workers=min(
                self.MAX_WORKERS,
                len(usable),
            ),
        )

        futures = {
            executor.submit(
                self._execute_provider,
                provider_name,
                request,
            ): provider_name
            for provider_name in usable
        }

        responses: list[ProviderResponse] = []

        started = perf_counter()

        try:

            remaining = self.EXECUTION_TIMEOUT

            try:

                for future in as_completed(
                    futures,
                    timeout=remaining,
                ):

                    provider_name = futures[
                        future
                    ]

                    try:

                        response = future.result()

                    except Exception as exc:

                        response = ProviderResponse(
                            provider=provider_name,
                            model="",
                            text="",
                            success=False,
                            latency=(
                                perf_counter()
                                - started
                            ),
                            confidence=0.0,
                            error=str(exc),
                        )

                    responses.append(response)

                    if response.success:
                        self._apply_success_state(
                            response
                        )
                    else:
                        self._apply_failure_state(
                            provider_name,
                            response.error
                            or "Provider execution failed.",
                        )

                    remaining = (
                        self.EXECUTION_TIMEOUT
                        - (
                            perf_counter()
                            - started
                        )
                    )

                    if remaining <= 0:
                        break

            except TimeoutError:

                pass

            finished_providers = {
                response.provider
                for response in responses
            }

            for provider_name in usable:

                if provider_name in finished_providers:
                    continue

                timeout_response = (
                    self._timeout_response(
                        provider_name
                    )
                )

                responses.append(
                    timeout_response
                )

                self._apply_failure_state(
                    provider_name,
                    timeout_response.error,
                )

            return responses

        finally:

            # Never wait for a provider that exceeded
            # the QIP execution deadline.
            executor.shutdown(
                wait=False,
                cancel_futures=True,
            )


multi_provider_executor = (
    MultiProviderExecutor()
)
