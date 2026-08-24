from dataclasses import dataclass, field
from typing import Any


@dataclass
class ExecutionContext:
    """
    Shared execution context for all tools.
    """

    user: str | None = None
    working_directory: str | None = None
    timeout: int = 60
    metadata: dict[str, Any] = field(default_factory=dict)