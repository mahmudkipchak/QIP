from pathlib import Path

from backend.app.tools.execution_context import ExecutionContext
from backend.app.tools.coding_engine import coding_engine


def test_coding_engine_writes_python_file(tmp_path):

    context = ExecutionContext(
        working_directory=str(tmp_path),
    )

    result = coding_engine.write_file(
        context=context,
        path="hello.py",
        content="print('hello')\n",
    )

    assert result.success is True

    file = Path(tmp_path) / "hello.py"

    assert file.exists()
    assert file.read_text(encoding="utf-8") == "print('hello')\n"
from backend.app.tools.execution_context import ExecutionContext
from backend.app.tools.coding_engine import coding_engine


def test_coding_engine_runs_python_file(tmp_path):

    context = ExecutionContext(
        working_directory=str(tmp_path),
    )

    write_result = coding_engine.write_file(
        context=context,
        path="hello.py",
        content="print('hello from coding engine')\n",
    )

    assert write_result.success is True

    result = coding_engine.run(
        context=context,
        command="python hello.py",
    )

    assert result.success is True
    assert "hello from coding engine" in result.output
from backend.app.tools.execution_context import ExecutionContext
from backend.app.tools.coding_engine import coding_engine


def test_coding_engine_captures_python_error(tmp_path):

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
    assert result.error
    assert (
        "NameError" in result.error
        or "undefined_variable" in result.error
    )
