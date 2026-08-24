import pytest

from backend.app.core.kernel import kernel
from backend.app.intelligence.patch_planner import patch_planner
from backend.app.intelligence.self_improvement_engine import (
    self_improvement_engine,
)
from backend.app.providers.provider_manager import provider_manager


def test_real_lmstudio_iterative_autonomous_repair(
    tmp_path,
):

    kernel.start()

    if not provider_manager.exists("lmstudio"):
        pytest.skip(
            "LM Studio provider is not registered."
        )

    provider = provider_manager.get(
        "lmstudio"
    )

    source = tmp_path / "broken.py"

    source.write_text(
        "value = 10\n"
        "result = value + '5'\n"
        "print(result)\n",
        encoding="utf-8",
    )

    source_code = source.read_text(
        encoding="utf-8"
    )

    regression = tmp_path / "regression.py"

    regression.write_text(
        """
import subprocess
import sys

result = subprocess.run(
    [sys.executable, "broken.py"],
    capture_output=True,
    text=True,
)

assert result.returncode == 0, result.stderr
assert result.stdout.strip() == "15", (
    f"Expected 15, got {result.stdout.strip()!r}"
)
""",
        encoding="utf-8",
    )

    diagnosis = {
        "error_type": "TypeError",
        "line": 2,
        "message": (
            "unsupported operand type(s) "
            "for +: 'int' and 'str'"
        ),
    }

    result = self_improvement_engine.repair(
        working_directory=str(tmp_path),
        provider=provider,
        planner=patch_planner,
        prompt=(
            "Fix the Python error. "
            "The final program must execute successfully."
        ),
        source_code=source_code,
        diagnosis=diagnosis,
        target_path="broken.py",
        test_command="python regression.py",
        max_attempts=3,
    )

    assert result.success is True
    assert result.status == "repaired"
    assert 1 <= result.attempts <= 3

    final_source = source.read_text(
        encoding="utf-8"
    )

    assert "result = value + '5'" not in final_source

    # Verify the final program behavior through regression.py.
    import subprocess
    import sys

    verification = subprocess.run(
        [sys.executable, "regression.py"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )

    assert verification.returncode == 0, (
        verification.stdout + "\n" + verification.stderr
    )
