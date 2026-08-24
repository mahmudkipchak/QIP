import json

import pytest

from backend.app.core.kernel import kernel
from backend.app.intelligence.autonomous_runner import (
    autonomous_runner,
)
from backend.app.intelligence.autonomous_task import (
    AutonomousTask,
)
from backend.app.providers.provider_manager import (
    provider_manager,
)


def test_real_lmstudio_autonomous_audit(
    tmp_path,
):

    kernel.start()

    if not provider_manager.exists("lmstudio"):
        pytest.skip(
            "LM Studio provider is not registered."
        )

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
            "Repair the Python program. "
            "The final program must execute successfully "
            "and produce exactly 15."
        ),
        test_command="python regression.py",
        max_attempts=3,
    )

    result = autonomous_runner.run(
        task,
        provider_name="lmstudio",
    )

    assert result.success is True
    assert result.status == "repaired"

    audit_path = (
        tmp_path
        / ".qip"
        / "autonomous_audit.jsonl"
    )

    assert audit_path.exists()

    entries = [
        json.loads(line)
        for line in audit_path.read_text(
            encoding="utf-8",
        ).splitlines()
        if line.strip()
    ]

    events = [
        entry["event"]
        for entry in entries
    ]

    assert "task_acquired" in events
    assert "repair_finished" in events

    finished = next(
        entry
        for entry in entries
        if entry["event"] == "repair_finished"
    )

    assert finished["success"] is True
    assert finished["status"] == "repaired"
    assert finished["provider"] == "lmstudio"
    assert finished["target_path"] == "broken.py"
