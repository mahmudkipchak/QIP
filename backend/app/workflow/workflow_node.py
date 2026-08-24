from dataclasses import dataclass, field
from typing import Any


@dataclass
class WorkflowNode:
    """
    Single workflow node.

    Represents one execution step.
    """

    id: str

    type: str

    agent: str | None = None

    provider: str | None = None

    depends_on: list[str] = field(default_factory=list)

    metadata: dict[str, Any] = field(default_factory=dict)