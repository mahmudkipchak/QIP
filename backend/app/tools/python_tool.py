import contextlib
import io

from backend.app.tools.base_tool import BaseTool
from backend.app.tools.execution_context import ExecutionContext
from backend.app.tools.tool_result import ToolResult


class PythonTool(BaseTool):
    """
    Executes Python code.
    """

    @property
    def name(self) -> str:
        return "python"

    def execute(
        self,
        context: ExecutionContext,
        code: str,
        **kwargs,
    ) -> ToolResult:

        output = io.StringIO()

        try:

            with contextlib.redirect_stdout(output):
                exec(
                    code,
                    {},
                    {},
                )

            return ToolResult(
                success=True,
                output=output.getvalue(),
            )

        except Exception as e:

            return ToolResult(
                success=False,
                error=str(e),
            )


python_tool = PythonTool()