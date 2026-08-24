from backend.app.intelligence.development_agent_request import (
    DevelopmentAgentRequest,
)
from backend.app.intelligence.provider_selector import (
    ProviderSelector,
)
from backend.app.intelligence.execution_plan import (
    ExecutionPlan,
)


class DevelopmentAgentSelector:
    """
    Selects the best available provider for a development
    agent request.

    Provider selection remains delegated to the existing
    QIP ProviderSelector and its performance memory.
    """

    def __init__(
        self,
        selector=None,
    ):
        self.selector = selector or ProviderSelector()

    def select(
        self,
        request: DevelopmentAgentRequest,
    ):
        if not request.task_instruction.strip():
            raise ValueError(
                "Development agent request cannot be empty."
            )

        plan = ExecutionPlan(
            prompt=request.task_instruction,
        )

        return self.selector.select(plan)


development_agent_selector = DevelopmentAgentSelector()
