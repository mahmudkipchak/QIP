from backend.app.providers.base_provider import BaseProvider


class ProviderManager:
    """
    Provider registry and operational availability manager.

    Registration and runtime availability are deliberately separated.

    list_providers()
        -> all registered providers

    usable_providers()
        -> providers currently considered usable
    """

    def __init__(self):

        self._providers: dict[str, BaseProvider] = {}

        self._default_provider: str | None = None

        self._operational_states = {}

    def register(
        self,
        provider: BaseProvider,
    ):

        self._providers[provider.name] = provider

        if self._default_provider is None:

            self._default_provider = provider.name

    def get(
        self,
        name: str,
    ) -> BaseProvider:

        if name not in self._providers:

            raise ValueError(
                f"Provider '{name}' is not registered."
            )

        return self._providers[name]

    def exists(
        self,
        name: str,
    ) -> bool:

        return name in self._providers

    def unregister(
        self,
        name: str,
    ):

        self._providers.pop(
            name,
            None,
        )

        self._operational_states.pop(
            name,
            None,
        )

        if self._default_provider == name:

            self._default_provider = None

    def clear(
        self,
    ):

        self._providers.clear()

        self._default_provider = None

        self._operational_states.clear()

    def get_default(
        self,
    ) -> BaseProvider:

        if self._default_provider is None:

            raise ValueError(
                "No default provider registered."
            )

        return self.get(
            self._default_provider,
        )

    def set_default(
        self,
        name: str,
    ):

        if name not in self._providers:

            raise ValueError(
                f"Provider '{name}' is not registered."
            )

        self._default_provider = name

    def default_name(
        self,
    ) -> str | None:

        return self._default_provider

    def all(
        self,
    ) -> list[BaseProvider]:

        return list(
            self._providers.values(),
        )

    def available(
        self,
    ) -> list[BaseProvider]:

        return sorted(
            self._providers.values(),
            key=lambda provider: (
                provider.priority,
                not provider.is_local,
            ),
        )

    def names(
        self,
    ) -> list[str]:

        return [
            provider.name
            for provider in self.available()
        ]

    def list_providers(
        self,
    ) -> list[str]:

        """
        Return ALL registered providers.

        Runtime failures never remove providers
        from the registry.
        """

        return self.names()

    # ==========================================================
    # Operational state
    # ==========================================================

    def refresh_operational_states(
        self,
    ):

        from backend.app.providers.health.operational_state import (
            provider_operational_state_manager,
        )

        states = (
            provider_operational_state_manager.check_all()
        )

        self._operational_states = {
            state.provider: state
            for state in states
        }

        return states

    def get_operational_state(
        self,
        provider_name: str,
    ):

        return self._operational_states.get(
            provider_name
        )

    def usable_providers(
        self,
        refresh: bool = False,
    ) -> list[str]:

        if refresh or not self._operational_states:

            self.refresh_operational_states()

        from backend.app.providers.health.provider_cooldown import (
            provider_cooldown,
        )

        result: list[str] = []

        for provider in self.available():

            state = self._operational_states.get(
                provider.name
            )

            if state is None:
                continue

            if not state.usable:
                continue

            if provider_cooldown.is_active(
                provider.name
            ):
                continue

            result.append(
                provider.name
            )

        return result

    def set_operational_state(
        self,
        state,
    ):

        self._operational_states[
            state.provider
        ] = state

    def mark_unavailable(
        self,
        provider_name: str,
        operational: str,
        detail: str = "",
    ):

        from backend.app.providers.health.operational_state import (
            OperationalState,
            ProviderOperationalState,
        )

        state = self._operational_states.get(
            provider_name
        )

        if state is None:

            state = ProviderOperationalState(
                provider=provider_name,
                connectivity="UNKNOWN",
                operational=OperationalState.ERROR,
                detail=detail,
            )

            self._operational_states[
                provider_name
            ] = state

        try:

            state.operational = (
                OperationalState(
                    operational
                )
            )

        except ValueError:

            state.operational = (
                OperationalState.ERROR
            )

        state.detail = detail

        if state.operational == OperationalState.READY:

            state.connectivity = "ONLINE"

        elif state.operational == OperationalState.OFFLINE:

            state.connectivity = "OFFLINE"

        elif state.operational == OperationalState.NOT_CONFIGURED:

            state.connectivity = "NOT_CONFIGURED"

        else:

            state.connectivity = "ONLINE"

        return state

    def mark_ready(
        self,
        provider_name: str,
        detail: str = "",
    ):

        from backend.app.providers.health.operational_state import (
            OperationalState,
            ProviderOperationalState,
        )

        state = self._operational_states.get(
            provider_name
        )

        if state is None:

            state = ProviderOperationalState(
                provider=provider_name,
                connectivity="ONLINE",
                operational=OperationalState.READY,
                detail=(
                    detail
                    or "Provider is ready."
                ),
            )

            self._operational_states[
                provider_name
            ] = state

        else:

            state.operational = (
                OperationalState.READY
            )

            state.connectivity = "ONLINE"

            state.detail = (
                detail
                or "Provider is ready."
            )

        return state

    def provider_is_usable(
        self,
        provider_name: str,
    ) -> bool:

        if provider_name not in self._providers:

            return False

        state = self._operational_states.get(
            provider_name
        )

        if state is None:

            return False

        if not state.usable:

            return False

        from backend.app.providers.health.provider_cooldown import (
            provider_cooldown,
        )

        return not provider_cooldown.is_active(
            provider_name
        )

    def trigger_recovery(
        self,
    ) -> list[str]:

        from backend.app.providers.health.recovery_manager import (
            provider_recovery_manager,
        )

        return (
            provider_recovery_manager
            .schedule_expired_recovery()
        )


provider_manager = ProviderManager()
