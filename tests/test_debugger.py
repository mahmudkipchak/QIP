from backend.app.tools.debugger import debugger


def test_debugger_parses_name_error():

    diagnosis = debugger.analyze(
        error="NameError: name 'undefined_variable' is not defined"
    )

    assert diagnosis.error_type == "NameError"
    assert "undefined_variable" in diagnosis.message
from backend.app.tools.execution_context import ExecutionContext
from backend.app.tools.coding_engine import coding_engine
from backend.app.tools.debugger import debugger


def test_debugger_analyzes_real_coding_engine_error(tmp_path):

    context = ExecutionContext(
        working_directory=str(tmp_path),
    )

    write_result = coding_engine.write_file(
        context=context,
        path="broken.py",
        content="print(undefined_variable)\n",
    )

    assert write_result.success is True

    result = coding_engine.run(
        context=context,
        command="python broken.py",
    )

    assert result.success is False

    diagnosis = debugger.analyze(
        error=result.error or "",
    )

    assert diagnosis.error_type == "NameError"
    assert "undefined_variable" in diagnosis.message
from backend.app.tools.debugger import debugger


def test_debugger_extracts_traceback_line():

    error = """Traceback (most recent call last):
  File "broken.py", line 7, in <module>
    print(undefined_variable)
NameError: name 'undefined_variable' is not defined
"""

    diagnosis = debugger.analyze(
        error=error,
    )

    assert diagnosis.error_type == "NameError"
    assert diagnosis.line == 7
    assert "undefined_variable" in diagnosis.message
from backend.app.tools.debugger import debugger


def test_debugger_extracts_clean_error_message():

    error = """Traceback (most recent call last):
  File "broken.py", line 7, in <module>
    print(undefined_variable)
NameError: name 'undefined_variable' is not defined
"""

    diagnosis = debugger.analyze(
        error=error,
    )

    assert diagnosis.error_type == "NameError"
    assert diagnosis.line == 7
    assert diagnosis.message == (
        "name 'undefined_variable' is not defined"
    )
from backend.app.tools.debugger import debugger


def test_debugger_extracts_type_error():

    error = """Traceback (most recent call last):
  File "broken.py", line 12, in <module>
    result = 10 + "5"
TypeError: unsupported operand type(s) for +: 'int' and 'str'
"""

    diagnosis = debugger.analyze(
        error=error,
    )

    assert diagnosis.error_type == "TypeError"
    assert diagnosis.line == 12
    assert diagnosis.message == (
        "unsupported operand type(s) for +: 'int' and 'str'"
    )
