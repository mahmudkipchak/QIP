from dataclasses import dataclass, field

from backend.app.providers.provider_request import ProviderRequest


@dataclass(slots=True)
class ExecutionPlan:
    """
    Universal execution plan for QIP.
    """

    prompt: str

    request: ProviderRequest | None = None

    agent: str | None = None

    providers: list[str] = field(default_factory=list)

    tools: list[str] = field(default_factory=list)

    workflow: str = "parallel"

    use_memory: bool = False

    use_knowledge: bool = False

    metadata: dict = field(default_factory=dict)

    status: str = "draft"