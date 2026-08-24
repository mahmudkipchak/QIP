import subprocess

from backend.app.tools.base_tool import BaseTool
from backend.app.tools.execution_context import ExecutionContext
from backend.app.tools.tool_result import ToolResult


class ShellTool(BaseTool):
    """
    Executes shell commands.
    """

    @property
    def name(self) -> str:
        return "shell"

    def execute(
        self,
        context: ExecutionContext,
        command: str,
        **kwargs,
    ) -> ToolResult:

        try:

            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                cwd=context.working_directory,
                timeout=context.timeout,
            )

            return ToolResult(
                success=result.returncode == 0,
                output=result.stdout,
                error=result.stderr if result.stderr else None,
                metadata={
                    "returncode": result.returncode,
                },
            )

        except Exception as e:

            return ToolResult(
                success=False,
                error=str(e),
            )


shell_tool = ShellTool()