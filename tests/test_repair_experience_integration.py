from pathlib import Path

from backend.app.intelligence.patch_planner import Patch
from backend.app.intelligence.self_improvement_engine import (
    self_improvement_engine,
)
from backend.app.memory.experience_memory import (
    experience_memory,
)


class FakePlanner:

    def __init__(self):
        self.calls = 0

    def plan(
        self,
        provider,
        prompt,
        source_code,
        diagnosis,
        target_path,
    ):

        self.calls += 1

        if self.calls == 1:

            return Patch(
                path=target_path,
                line=2,
                content="result = undefined_variable",
            )

        return Patch(
            path=target_path,
            line=2,
            content="result = value + 5",
        )


class FakeProvider:
    pass


def test_repair_persists_complete_experience(
    tmp_path,
):

    project = Path(tmp_path)

    source = project / "calculator.py"

    source.write_text(
        "value = 10\n"
        "result = value + '5'\n"
        "print(result)\n",
        encoding="utf-8",
    )

    diagnosis = {
        "error_type": "TypeError",
        "line": 2,
        "message": "invalid addition",
    }

    result = self_improvement_engine.repair(
        working_directory=str(project),
        provider=FakeProvider(),
        planner=FakePlanner(),
        prompt="Repair the program.",
        source_code=source.read_text(
            encoding="utf-8",
        ),
        diagnosis=diagnosis,
        target_path="calculator.py",
        test_command="python -c \"import calculator\"",
        max_attempts=3,
    )

    assert result.success is True
    assert result.status == "repaired"
    assert result.attempts == 2

    assert result.experience_id is not None

    record = experience_memory.get(
        result.experience_id,
    )

    assert record is not None

    assert record.error_type == "TypeError"
    assert record.target_path == "calculator.py"
    assert record.attempts == 2

    assert "undefined_variable" in (
        record.failed_patches
    )

    assert "value + 5" in (
        record.successful_patch
    )


def test_failed_repair_is_persisted(
    tmp_path,
):

    project = Path(tmp_path)

    source = project / "broken.py"

    source.write_text(
        "value = 10\n"
        "result = value + 5\n"
        "print(result)\n",
        encoding="utf-8",
    )

    class AlwaysBadPlanner:

        def plan(
            self,
            provider,
            prompt,
            source_code,
            diagnosis,
            target_path,
        ):

            return Patch(
                path=target_path,
                line=2,
                content="result = undefined_variable",
            )

    diagnosis = {
        "error_type": "NameError",
        "line": 2,
        "message": "undefined variable",
    }

    result = self_improvement_engine.repair(
        working_directory=str(project),
        provider=FakeProvider(),
        planner=AlwaysBadPlanner(),
        prompt="Repair the program.",
        source_code=source.read_text(
            encoding="utf-8",
        ),
        diagnosis=diagnosis,
        target_path="broken.py",
        test_command="python -c \"import broken\"",
        max_attempts=3,
    )

    assert result.success is False
    assert result.status == "max_attempts"
    assert result.attempts == 3
    assert result.experience_id is not None

    record = experience_memory.get(
        result.experience_id,
    )

    assert record is not None
    assert record.error_type == "NameError"
    assert record.attempts == 3
    assert "undefined_variable" in (
        record.failed_patches
    )
