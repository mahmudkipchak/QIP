from backend.app.core.kernel import kernel
from backend.app.providers.health.operational_state import (
    OperationalState,
    provider_operational_state_manager,
)


def test_provider_operational_state():

    kernel.start()

    states = (
        provider_operational_state_manager.check_all()
    )

    print("\n========== OPERATIONAL STATE ==========")

    for state in states:

        print(
            f"{state.provider:10} "
            f"connectivity={state.connectivity:16} "
            f"operational={state.operational:18} "
            f"usable={state.usable}"
        )

        if state.detail:
            print(
                f"  detail: {state.detail[:200]}"
            )

    usable = (
        provider_operational_state_manager
        .usable_providers(states)
    )

    print(
        "\nUSABLE PROVIDERS:",
        usable,
    )

    print("========================================")

    assert states

    for state in states:

        assert isinstance(
            state.operational,
            OperationalState,
        )

        assert isinstance(
            state.usable,
            bool,
        )
