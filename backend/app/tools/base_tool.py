from abc import ABC, abstractmethod

from backend.app.tools.execution_context import ExecutionContext
from backend.app.tools.tool_result import ToolResult


class BaseTool(ABC):
    """
    Base interface for all QIP tools.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def execute(
        self,
        context: ExecutionContext,
        **kwargs,
    ) -> ToolResult:
        pass