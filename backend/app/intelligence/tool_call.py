from dataclasses import dataclass, field
from typing import Any


@dataclass
class ToolCall:
    """
    Planned tool invocation.
    """

    tool: str

    arguments: dict[str, Any] = field(default_factory=dict)

    required: bool = True

    reason: str = ""