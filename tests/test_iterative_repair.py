from pathlib import Path

from backend.app.intelligence.patch_planner import Patch
from backend.app.intelligence.self_improvement_engine import (
    self_improvement_engine,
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


def test_iterative_repair_retries_after_failed_patch(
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

    planner = FakePlanner()

    result = self_improvement_engine.repair(
        working_directory=str(project),
        provider=FakeProvider(),
        planner=planner,
        prompt="Repair the Python program.",
        source_code=source.read_text(
            encoding="utf-8",
        ),
        diagnosis={
            "error_type": "TypeError",
            "line": 2,
            "message": "invalid addition",
        },
        target_path="calculator.py",
        test_command="python -c \"import calculator\"",
        max_attempts=3,
    )

    assert result.success is True
    assert result.status == "repaired"
    assert result.attempts == 2
    assert planner.calls == 2

    final_source = source.read_text(
        encoding="utf-8",
    )

    assert "result = value + 5" in final_source


def test_iterative_repair_stops_after_max_attempts(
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

    class AlwaysBadPlanner:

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

            return Patch(
                path=target_path,
                line=2,
                content="result = undefined_variable",
            )

    planner = AlwaysBadPlanner()

    result = self_improvement_engine.repair(
        working_directory=str(project),
        provider=FakeProvider(),
        planner=planner,
        prompt="Repair the Python program.",
        source_code=source.read_text(
            encoding="utf-8",
        ),
        diagnosis={
            "error_type": "TypeError",
            "line": 2,
            "message": "invalid addition",
        },
        target_path="calculator.py",
        test_command="python -c \"import calculator\"",
        max_attempts=3,
    )

    assert result.success is False
    assert result.status == "max_attempts"
    assert result.attempts == 3
    assert planner.calls == 3
