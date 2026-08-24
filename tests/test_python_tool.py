from backend.app.core.kernel import kernel
from backend.app.tools.execution_context import ExecutionContext
from backend.app.tools.tool_executor import tool_executor


def test_python_print():

    kernel.start()

    context = ExecutionContext()

    result = tool_executor.execute(
        "python",
        context,
        code="print(2 + 2)",
    )

    assert result.success is True
    assert result.error is None
    assert result.output.strip() == "4"


def test_python_variable():

    kernel.start()

    context = ExecutionContext()

    result = tool_executor.execute(
        "python",
        context,
        code="""
x = 10
y = 5
print(x + y)
""",
    )

    assert result.success is True
    assert result.output.strip() == "15"


def test_python_exception():

    kernel.start()

    context = ExecutionContext()

    result = tool_executor.execute(
        "python",
        context,
        code="raise Exception('test')",
    )

    assert result.success is False
    assert result.error is not None