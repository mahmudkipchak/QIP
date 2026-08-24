from pathlib import Path

from backend.app.intelligence.autonomous_runner import (
    AutonomousRunner,
)

from backend.app.intelligence.autonomous_task import (
    AutonomousTask,
)


class FakeProvider:
    pass


class CapturingPlanner:

    def __init__(self):
        self.experience_context = None

    def plan(
        self,
        provider,
        prompt,
        source_code,
        diagnosis,
        target_path,
        experience_context="",
    ):
        self.experience_context = experience_context

        from backend.app.intelligence.patch_planner import Patch

        return Patch(
            path=target_path,
            line=2,
            content="result = value + 5",
        )


def test_runner_passes_experience_context_to_planner(
    tmp_path,
):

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
assert result.stdout.strip() == "15"
""",
        encoding="utf-8",
    )

    experience = (
        '{"successful_patch": '
        '{"content": "result = value + 5"}}'
    )

    task = AutonomousTask(
        working_directory=str(tmp_path),
        source_code=source.read_text(
            encoding="utf-8",
        ),
        diagnosis={
            "error_type": "TypeError",
            "line": 2,
            "message": "int and str",
        },
        target_path="broken.py",
        prompt="Repair the TypeError.",
        test_command="python regression.py",
        max_attempts=1,
        experience_context=experience,
    )

    planner = CapturingPlanner()

    engine = AutonomousRunner(
        max_tasks=1,
        max_attempts_per_task=1,
    )

    # Replace the global engine only for this isolated test.
    import backend.app.intelligence.autonomous_runner as runner_module

    original_engine = (
        runner_module.self_improvement_engine
    )

    class FakeEngine:

        def repair(self, **kwargs):

            assert (
                kwargs["experience_context"]
                == experience
            )

            patch = planner.plan(
                provider=kwargs["provider"],
                prompt=kwargs["prompt"],
                source_code=kwargs["source_code"],
                diagnosis=kwargs["diagnosis"],
                target_path=kwargs["target_path"],
                experience_context=kwargs[
                    "experience_context"
                ],
            )

            return type(
                "FakeRepairResult",
                (),
                {
                    "success": True,
                    "status": "repaired",
                    "attempts": 1,
                    "error": None,
                    "patch": patch,
                },
            )()

    runner_module.self_improvement_engine = (
        FakeEngine()
    )

    class FakeProviderManager:

        @staticmethod
        def exists(name):
            return True

        @staticmethod
        def get(name):
            return FakeProvider()

    original_provider_manager = (
        runner_module.provider_manager
    )

    runner_module.provider_manager = (
        FakeProviderManager()
    )

    try:

        result = engine.run(
            task,
            provider_name="fake",
        )

    finally:

        runner_module.self_improvement_engine = (
            original_engine
        )

        runner_module.provider_manager = (
            original_provider_manager
        )

    assert result.success is True

    assert (
        planner.experience_context
        == experience
    )
