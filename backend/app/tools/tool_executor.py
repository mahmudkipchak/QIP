from backend.app.tools.execution_context import ExecutionContext
from backend.app.tools.tool_manager import tool_manager
from backend.app.tools.tool_result import ToolResult


class ToolExecutor:
    """
    Central executor for all QIP tools.
    """

    def execute(
        self,
        tool_name: str,
        context: ExecutionContext,
        **kwargs,
    ) -> ToolResult:

        tool = tool_manager.get(tool_name)

        return tool.execute(
            context=context,
            **kwargs,
        )


tool_executor = ToolExecutor()