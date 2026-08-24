from pathlib import Path

from backend.app.tools.execution_context import ExecutionContext
from backend.app.tools.tool_result import ToolResult


class PatchEngine:
    """
    Applies controlled source-code patches.
    """

    def replace_line(
        self,
        context: ExecutionContext,
        path: str,
        line: int,
        content: str,
    ) -> ToolResult:

        try:
            if not context.working_directory:
                return ToolResult(
                    success=False,
                    error="Working directory is not configured.",
                )

            if line < 1:
                return ToolResult(
                    success=False,
                    error="Line number must be greater than zero.",
                )

            base = Path(
                context.working_directory
            ).resolve()

            target = (
                base / path
            ).resolve()

            if (
                base != target
                and base not in target.parents
            ):
                return ToolResult(
                    success=False,
                    error="Path escapes the working directory.",
                )

            if not target.exists():
                return ToolResult(
                    success=False,
                    error=f"File not found: {path}",
                )

            lines = target.read_text(
                encoding="utf-8",
            ).splitlines(
                keepends=True,
            )

            index = line - 1

            if index >= len(lines):
                return ToolResult(
                    success=False,
                    error=(
                        f"Line {line} does not exist "
                        f"in {path}."
                    ),
                )

            if not content.endswith("\n"):
                content += "\n"

            lines[index] = content

            target.write_text(
                "".join(lines),
                encoding="utf-8",
            )

            return ToolResult(
                success=True,
                output={
                    "path": str(target),
                    "line": line,
                },
            )

        except Exception as exc:
            return ToolResult(
                success=False,
                error=str(exc),
            )


patch_engine = PatchEngine()
