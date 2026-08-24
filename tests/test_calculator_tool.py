from backend.app.core.kernel import kernel
from backend.app.tools.execution_context import ExecutionContext
from backend.app.tools.tool_executor import tool_executor


def test_calculator_addition():

    kernel.start()

    context = ExecutionContext()

    result = tool_executor.execute(
        "calculator",
        context,
        expression="2+2",
    )

    assert result.success is True
    assert result.output == 4


def test_calculator_multiplication():

    kernel.start()

    context = ExecutionContext()

    result = tool_executor.execute(
        "calculator",
        context,
        expression="15*15",
    )

    assert result.success is True
    assert result.output == 225


def test_calculator_division():

    kernel.start()

    context = ExecutionContext()

    result = tool_executor.execute(
        "calculator",
        context,
        expression="100/4",
    )

    assert result.success is True
    assert result.output == 25


def test_calculator_invalid_expression():

    kernel.start()

    context = ExecutionContext()

    result = tool_executor.execute(
        "calculator",
        context,
        expression="2+++***5",
    )

    assert result.success is False
    assert result.error is not None