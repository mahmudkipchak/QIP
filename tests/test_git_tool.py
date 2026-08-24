from backend.app.core.kernel import kernel
from backend.app.tools.execution_context import ExecutionContext
from backend.app.tools.tool_executor import tool_executor


def test_git_status():

    kernel.start()

    context = ExecutionContext()

    result = tool_executor.execute(
        "git",
        context,
        command="status",
    )

    assert result.success is True
    assert "On branch" in result.output


def test_git_branch():

    kernel.start()

    context = ExecutionContext()

    result = tool_executor.execute(
        "git",
        context,
        command="branch",
    )

    assert result.success is True


def test_git_invalid_command():

    kernel.start()

    context = ExecutionContext()

    result = tool_executor.execute(
        "git",
        context,
        command="this_command_does_not_exist",
    )

    assert result.success is False
    assert result.error is not None