from pathlib import Path

from backend.app.tools.execution_context import ExecutionContext
from backend.app.tools.coding_engine import coding_engine
from backend.app.tools.patch_engine import patch_engine


def test_patch_engine_replaces_single_line(tmp_path):

    context = ExecutionContext(
        working_directory=str(tmp_path),
    )

    write_result = coding_engine.write_file(
        context=context,
        path="broken.py",
        content=(
            "value = 10\n"
            "result = value + '5'\n"
            "print(result)\n"
        ),
    )

    assert write_result.success is True

    result = patch_engine.replace_line(
        context=context,
        path="broken.py",
        line=2,
        content="result = value + 5\n",
    )

    assert result.success is True

    file = Path(tmp_path) / "broken.py"

    assert file.read_text(encoding="utf-8") == (
        "value = 10\n"
        "result = value + 5\n"
        "print(result)\n"
    )
from backend.app.tools.execution_context import ExecutionContext
from backend.app.tools.coding_engine import coding_engine
from backend.app.tools.debugger import debugger
from backend.app.tools.patch_engine import patch_engine


def test_code_debug_patch_and_rerun_cycle(tmp_path):

    context = ExecutionContext(
        working_directory=str(tmp_path),
    )

    write_result = coding_engine.write_file(
        context=context,
        path="broken.py",
        content=(
            "value = 10\n"
            "result = value + '5'\n"
            "print(result)\n"
        ),
    )

    assert write_result.success is True

    first_run = coding_engine.run(
        context=context,
        command="python broken.py",
    )

    assert first_run.success is False

    diagnosis = debugger.analyze(
        error=first_run.error or "",
    )

    assert diagnosis.error_type == "TypeError"
    assert diagnosis.line == 2

    patch_result = patch_engine.replace_line(
        context=context,
        path="broken.py",
        line=diagnosis.line,
        content="result = value + 5\n",
    )

    assert patch_result.success is True

    second_run = coding_engine.run(
        context=context,
        command="python broken.py",
    )

    assert second_run.success is True
    assert "15" in second_run.output
