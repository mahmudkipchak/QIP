from pathlib import Path

from backend.app.tools.execution_context import ExecutionContext
from backend.app.tools.tool_result import ToolResult
from backend.app.tools.shell_tool import shell_tool


class CodingEngine:
    """
    Basic coding engine.

    Writes generated source code and executes
    commands inside the active working directory.
    """

    def write_file(
        self,
        context: ExecutionContext,
        path: str,
        content: str,
    ) -> ToolResult:

        try:
            if not context.working_directory:
                return ToolResult(
                    success=False,
                    error="Working directory is not configured.",
                )

            base = Path(context.working_directory).resolve()
            target = (base / path).resolve()

            if base != target and base not in target.parents:
                return ToolResult(
                    success=False,
                    error="Path escapes the working directory.",
                )

            target.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            target.write_text(
                content,
                encoding="utf-8",
            )

            return ToolResult(
                success=True,
                output={
                    "path": str(target),
                    "size": target.stat().st_size,
                },
            )

        except Exception as exc:
            return ToolResult(
                success=False,
                error=str(exc),
            )

    def run(
        self,
        context: ExecutionContext,
        command: str,
    ) -> ToolResult:

        return shell_tool.execute(
            context=context,
            command=command,
        )


coding_engine = CodingEngine()
