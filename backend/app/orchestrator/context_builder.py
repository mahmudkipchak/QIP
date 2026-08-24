from backend.app.orchestrator.execution_context import (
    ExecutionContext,
)


class ContextBuilder:
    """
    Builds execution context.

    ProviderRequest already exists
    inside ExecutionPlan.
    """

    def build(
        self,
        task,
    ) -> ExecutionContext:

        context = ExecutionContext(
            plan=task.plan,
        )

        context.request = task.plan.request

        context.metadata["task"] = task

        return context


context_builder = ContextBuilder()