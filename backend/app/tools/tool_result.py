from dataclasses import dataclass, field
from typing import Any


@dataclass
class ToolResult:
    """
    Result returned by every QIP tool.
    """

    success: bool
    output: Any = None
    error: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)