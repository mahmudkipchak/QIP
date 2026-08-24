from backend.app.intelligence.execution_plan import (
    ExecutionPlan,
)

from backend.app.providers.provider_manager import (
    provider_manager,
)

from backend.app.providers.performance.provider_performance_memory import (
    provider_performance_memory,
)

from backend.app.router.request_analyzer import (
    request_analyzer,
)


class ProviderSelector:
    """
    Intelligent provider candidate selector.

    Selection consists of:

    1. Request classification.
    2. Operational filtering.
    3. Cooldown filtering.
    4. Historical performance ranking.

    Providers are never removed from the registry.
    """

    MAX_PROVIDERS = 3

    def select(
        self,
        plan: ExecutionPlan,
    ) -> ExecutionPlan:

        request_type = (
            request_analyzer.analyze(
                plan.prompt
            )
        )

        task_type = request_type.value

        plan.metadata[
            "request_type"
        ] = task_type

        usable = (
            provider_manager.usable_providers()
        )

        ranked = sorted(
            usable,
            key=lambda provider_name: (
                provider_performance_memory.score(
                    provider_name,
                    task_type,
                )
            ),
            reverse=True,
        )

        selected = ranked[
            : self.MAX_PROVIDERS
        ]

        # Never leave the plan empty when a usable
        # provider exists.
        if not selected and usable:

            selected = [
                usable[0]
            ]

        plan.providers = selected

        plan.metadata[
            "provider_scores"
        ] = {
            provider: (
                provider_performance_memory.score(
                    provider,
                    task_type,
                )
            )
            for provider in selected
        }

        return plan


provider_selector = ProviderSelector()
