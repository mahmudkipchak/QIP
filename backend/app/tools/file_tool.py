from pathlib import Path

from backend.app.tools.base_tool import BaseTool
from backend.app.tools.execution_context import ExecutionContext
from backend.app.tools.tool_result import ToolResult


class FileTool(BaseTool):
    """
    File operations.
    """

    @property
    def name(self) -> str:
        return "file"

    def execute(
        self,
        context: ExecutionContext,
        path: str,
        **kwargs,
    ) -> ToolResult:

        try:

            file = Path(path)

            if not file.exists():
                return ToolResult(
                    success=False,
                    error=f"File not found: {path}",
                )

            return ToolResult(
                success=True,
                output={
                    "name": file.name,
                    "suffix": file.suffix,
                    "size": file.stat().st_size,
                    "path": str(file.resolve()),
                },
            )

        except Exception as e:

            return ToolResult(
                success=False,
                error=str(e),
            )


file_tool = FileTool()