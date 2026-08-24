from backend.app.intelligence.autonomous_runner import (
    AutonomousRunner,
)
from backend.app.intelligence.autonomous_task import (
    AutonomousTask,
)


def _task(tmp_path):

    source = tmp_path / "test.py"

    source.write_text(
        "print('test')\n",
        encoding="utf-8",
    )

    return AutonomousTask(
        working_directory=str(tmp_path),
        source_code="print('test')\n",
        diagnosis={},
        target_path="test.py",
        prompt="Test task.",
        test_command="python test.py",
    )


def test_autonomous_runner_global_task_budget(
    tmp_path,
):

    runner = AutonomousRunner(
        max_tasks=1,
        max_attempts_per_task=1,
    )

    task = _task(tmp_path)

    first = runner.run(
        task,
        provider_name="missing-provider",
    )

    assert first.success is False
    assert first.status == "provider_not_found"

    assert runner.tasks_used == 1
    assert runner.remaining_tasks == 0

    second = runner.run(
        task,
        provider_name="missing-provider",
    )

    assert second.success is False
    assert second.status == "budget_exhausted"

    assert runner.tasks_used == 1


def test_autonomous_runner_budget_reset(
    tmp_path,
):

    runner = AutonomousRunner(
        max_tasks=1,
        max_attempts_per_task=1,
    )

    task = _task(tmp_path)

    first = runner.run(
        task,
        provider_name="missing-provider",
    )

    assert first.status == "provider_not_found"
    assert runner.tasks_used == 1

    runner.reset_budget()

    assert runner.tasks_used == 0
    assert runner.remaining_tasks == 1
