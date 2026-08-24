import os

from backend.app.core.kernel import kernel
from backend.app.tools.execution_context import ExecutionContext
from backend.app.tools.tool_executor import tool_executor


def test_shell_directory_listing():

    kernel.start()

    context = ExecutionContext()

    command = "dir" if os.name == "nt" else "ls"

    result = tool_executor.execute(
        "shell",
        context,
        command=command,
    )

    assert result.success is True
    assert result.output != ""


def test_shell_echo():

    kernel.start()

    context = ExecutionContext()

    result = tool_executor.execute(
        "shell",
        context,
        command="echo hello",
    )

    assert result.success is True
    assert "hello" in result.output.lower()


def test_shell_invalid_command():

    kernel.start()

    context = ExecutionContext()

    result = tool_executor.execute(
        "shell",
        context,
        command="this_command_does_not_exist_12345",
    )

    assert result.success is False
    assert result.error is not None