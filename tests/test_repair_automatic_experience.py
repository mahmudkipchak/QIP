from pathlib import Path

from backend.app.intelligence.patch_planner import Patch
from backend.app.intelligence.self_improvement_engine import (
    self_improvement_engine,
)
from backend.app.memory.experience_memory import (
    experience_memory,
)


class CapturingPlanner:

    def __init__(self):
        self.contexts = []

    def plan(
        self,
        provider,
        prompt,
        source_code,
        diagnosis,
        target_path,
        experience_context="",
    ):

        self.contexts.append(
            experience_context
        )

        return Patch(
            path=target_path,
            line=2,
            content="result = value + 5",
        )


class FakeProvider:
    pass


def test_repair_automatically_uses_previous_experience(
    tmp_path,
):

    experience_memory.save(
        error_type="AutoRetrieverTypeError",
        error_message="int and str",
        diagnosis={
            "error_type": "AutoRetrieverTypeError",
            "line": 2,
            "message": "int and str",
        },
        target_path="calculator.py",
        attempts=1,
        failed_patches=[],
        successful_patch={
            "path": "calculator.py",
            "line": 2,
            "content": "result = value + 5",
        },
        test_output="15",
    )

    project = Path(tmp_path)

    source = project / "calculator.py"

    source.write_text(
        "value = 10\n"
        "result = value + '5'\n"
        "print(result)\n",
        encoding="utf-8",
    )

    planner = CapturingPlanner()

    result = self_improvement_engine.repair(
        working_directory=str(project),
        provider=FakeProvider(),
        planner=planner,
        prompt="Fix the TypeError.",
        source_code=source.read_text(
            encoding="utf-8",
        ),
        diagnosis={
            "error_type": "AutoRetrieverTypeError",
            "line": 2,
            "message": "int and str",
        },
        target_path="calculator.py",
        test_command="python calculator.py",
        max_attempts=1,
    )

    assert result.success is True

    assert planner.contexts

    assert (
        "result = value + 5"
        in planner.contexts[0]
    )
