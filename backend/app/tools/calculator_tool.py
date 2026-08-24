from backend.app.tools.base_tool import BaseTool
from backend.app.tools.execution_context import ExecutionContext
from backend.app.tools.tool_result import ToolResult


class CalculatorTool(BaseTool):
    """
    Calculator tool.
    """

    @property
    def name(self) -> str:
        return "calculator"

    def execute(
        self,
        context: ExecutionContext,
        expression: str,
        **kwargs,
    ) -> ToolResult:

        try:

            result = eval(
                expression,
                {"__builtins__": {}},
                {},
            )

            return ToolResult(
                success=True,
                output=result,
            )

        except Exception as e:

            return ToolResult(
                success=False,
                error=str(e),
            )


calculator_tool = CalculatorTool()