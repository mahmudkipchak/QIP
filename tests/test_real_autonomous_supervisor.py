import subprocess
import sys

from backend.app.core.kernel import kernel

from backend.app.intelligence.autonomous_supervisor import (
    autonomous_supervisor,
)

from backend.app.intelligence.autonomous_task import (
    AutonomousTask,
)

from backend.app.intelligence.autonomous_task_queue import (
    AutonomousTaskQueue,
)

from backend.app.providers.provider_manager import (
    provider_manager,
)


def test_real_lmstudio_autonomous_supervisor(
    tmp_path,
):

    kernel.start()

    if not provider_manager.exists("lmstudio"):
        return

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

    task = AutonomousTask(
        working_directory=str(tmp_path),
        source_code=source.read_text(
            encoding="utf-8",
        ),
        diagnosis={
            "error_type": "TypeError",
            "line": 2,
            "message": (
                "unsupported operand type(s) "
                "for +: 'int' and 'str'"
            ),
        },
        target_path="broken.py",
        prompt=(
            "Repair the Python program so that "
            "it executes successfully and passes "
            "the regression test."
        ),
        test_command="python regression.py",
        max_attempts=3,
    )

    queue = AutonomousTaskQueue()

    queue.add(task)

    result = autonomous_supervisor.run(
        queue=queue,
        provider_name="lmstudio",
        max_cycles=3,
        max_retries_per_task=1,
    )

    assert result.success is True
    assert result.status == "completed"

    assert result.cycles >= 1
    assert result.tasks_completed >= 1

    final_source = source.read_text(
        encoding="utf-8",
    )

    assert "value + '5'" not in final_source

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

    assert verification.stdout.strip() == ""
