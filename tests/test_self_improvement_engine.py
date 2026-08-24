from pathlib import Path

from backend.app.intelligence.patch_planner import Patch
from backend.app.intelligence.self_improvement_engine import (
    self_improvement_engine,
)


def test_self_improvement_accepts_passing_candidate(
    tmp_path,
):

    project = Path(tmp_path)

    source = project / "calculator.py"

    source.write_text(
        "value = 10\n"
        "result = value + 5\n"
        "print(result)\n",
        encoding="utf-8",
    )

    patch = Patch(
        path="calculator.py",
        line=2,
        content="result = value + 10",
    )

    result = self_improvement_engine.improve(
        working_directory=str(project),
        patch=patch,
        test_command="python -c \"import calculator\"",
    )

    assert result.success is True
    assert result.status == "candidate_passed"

    updated = source.read_text(
        encoding="utf-8",
    )

    assert "result = value + 10" in updated


def test_self_improvement_rejects_failing_candidate(
    tmp_path,
):

    project = Path(tmp_path)

    source = project / "calculator.py"

    source.write_text(
        "value = 10\n"
        "result = value + 5\n"
        "print(result)\n",
        encoding="utf-8",
    )

    patch = Patch(
        path="calculator.py",
        line=2,
        content="result = undefined_variable",
    )

    result = self_improvement_engine.improve(
        working_directory=str(project),
        patch=patch,
        test_command="python -c \"import calculator\"",
    )

    assert result.success is False
    assert result.status == "rejected"

    restored = source.read_text(
        encoding="utf-8",
    )

    assert "result = value + 5" in restored
    assert "undefined_variable" not in restored
