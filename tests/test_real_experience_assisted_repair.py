import pytest

from backend.app.core.kernel import kernel
from backend.app.intelligence.patch_planner import patch_planner
from backend.app.intelligence.self_improvement_engine import (
    self_improvement_engine,
)
from backend.app.memory.experience_memory import (
    experience_memory,
)
from backend.app.providers.provider_manager import provider_manager


def test_real_lmstudio_uses_previous_repair_experience(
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

    # ---------------------------------------------------------
    # Seed previous successful experience.
    # ---------------------------------------------------------

    experience_id = experience_memory.save(
        error_type="ExperienceTypeError",
        error_message=(
            "unsupported operand type(s) "
            "for +: 'int' and 'str'"
        ),
        diagnosis={
            "error_type": "ExperienceTypeError",
            "line": 2,
            "message": (
                "unsupported operand type(s) "
                "for +: 'int' and 'str'"
            ),
        },
        target_path="broken.py",
        attempts=1,
        failed_patches=[],
        successful_patch={
            "path": "broken.py",
            "line": 2,
            "content": "result = value + 5",
        },
        test_output="15",
    )

    assert experience_id is not None

    # ---------------------------------------------------------
    # Create a NEW broken project.
    # ---------------------------------------------------------

    source = tmp_path / "broken.py"

    source.write_text(
        "value = 10\n"
        "result = value + '5'\n"
        "print(result)\n",
        encoding="utf-8",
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
        "error_type": "ExperienceTypeError",
        "line": 2,
        "message": (
            "unsupported operand type(s) "
            "for +: 'int' and 'str'"
        ),
    }

    source_code = source.read_text(
        encoding="utf-8"
    )

    # ---------------------------------------------------------
    # Autonomous repair.
    # Retriever should automatically find
    # the seeded experience.
    # ---------------------------------------------------------

    result = self_improvement_engine.repair(
        working_directory=str(tmp_path),
        provider=provider,
        planner=patch_planner,
        prompt=(
            "Fix the Python error. "
            "The final program must execute successfully. "
            "Use previous repair experience when relevant, "
            "but verify it against the current source code."
        ),
        source_code=source_code,
        diagnosis=diagnosis,
        target_path="broken.py",
        test_command="python regression.py",
        max_attempts=3,
    )

    # ---------------------------------------------------------
    # Repair result.
    # ---------------------------------------------------------

    assert result.success is True
    assert result.status == "repaired"
    assert 1 <= result.attempts <= 3

    assert result.patch is not None

    assert result.patch.path == "broken.py"

    assert result.patch.content

    # ---------------------------------------------------------
    # Verify source was actually repaired.
    # ---------------------------------------------------------

    final_source = source.read_text(
        encoding="utf-8"
    )

    assert "result = value + '5'" not in final_source

    # ---------------------------------------------------------
    # Verify final behavior.
    # ---------------------------------------------------------

    import subprocess
    import sys

    verification = subprocess.run(
        [sys.executable, "regression.py"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )

    assert verification.returncode == 0, (
        verification.stdout
        + "\n"
        + verification.stderr
    )

    # ---------------------------------------------------------
    # Verify new experience was recorded.
    # ---------------------------------------------------------

    assert result.experience_id is not None

    assert (
        result.experience_id != experience_id
    )
