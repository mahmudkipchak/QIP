from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone


@dataclass(slots=True)
class CooldownState:
    provider: str
    reason: str
    until: datetime


class ProviderCooldown:
    """
    Tracks temporary provider cooldowns.

    A provider remains registered while it is in cooldown.
    Cooldown only prevents temporary routing attempts.
    """

    DEFAULT_SECONDS = 300

    def __init__(
        self,
        default_seconds: int = DEFAULT_SECONDS,
    ):
        self.default_seconds = default_seconds

        self._states: dict[
            str,
            CooldownState,
        ] = {}

    def set(
        self,
        provider: str,
        reason: str,
        seconds: int | None = None,
    ) -> CooldownState:

        duration = (
            seconds
            if seconds is not None
            else self.default_seconds
        )

        state = CooldownState(
            provider=provider,
            reason=reason,
            until=(
                datetime.now(timezone.utc)
                + timedelta(
                    seconds=duration
                )
            ),
        )

        self._states[provider] = state

        return state

    def is_active(
        self,
        provider: str,
    ) -> bool:

        state = self._states.get(
            provider
        )

        if state is None:
            return False

        return (
            datetime.now(timezone.utc)
            < state.until
        )

    def is_expired(
        self,
        provider: str,
    ) -> bool:

        state = self._states.get(
            provider
        )

        if state is None:
            return False

        return (
            datetime.now(timezone.utc)
            >= state.until
        )

    def expired_providers(
        self,
    ) -> list[str]:

        now = datetime.now(
            timezone.utc
        )

        return [
            provider
            for provider, state
            in self._states.items()
            if now >= state.until
        ]

    def remaining_seconds(
        self,
        provider: str,
    ) -> float:

        state = self._states.get(
            provider
        )

        if state is None:
            return 0.0

        remaining = (
            state.until
            - datetime.now(timezone.utc)
        ).total_seconds()

        return max(
            0.0,
            remaining,
        )

    def reason(
        self,
        provider: str,
    ) -> str | None:

        state = self._states.get(
            provider
        )

        if state is None:
            return None

        return state.reason

    def clear(
        self,
        provider: str,
    ) -> None:

        self._states.pop(
            provider,
            None,
        )

    def clear_all(
        self,
    ) -> None:

        self._states.clear()


provider_cooldown = ProviderCooldown()
