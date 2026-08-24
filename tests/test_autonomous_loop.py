from backend.app.intelligence.autonomous_controller import (
    AutonomousController,
    autonomous_controller,
)
from backend.app.intelligence.autonomous_loop import (
    AutonomousLoop,
)
from backend.app.intelligence.autonomous_runner import (
    AutonomousRunResult,
)
from backend.app.intelligence.autonomous_task import (
    AutonomousTask,
)


class FakeRunner:

    def __init__(self):
        self.calls = 0

    def run(
        self,
        task,
        provider_name="lmstudio",
    ):

        self.calls += 1

        return AutonomousRunResult(
            success=True,
            status="repaired",
            attempts=1,
        )


def make_task():

    return AutonomousTask(
        working_directory=".",
        source_code="print('test')",
        diagnosis={},
        target_path="test.py",
        prompt="Test.",
        test_command="python test.py",
    )


def test_autonomous_loop_processes_tasks():

    autonomous_controller.start()

    runner = FakeRunner()
    loop = AutonomousLoop(
        runner=runner,
    )

    tasks = [
        make_task(),
        make_task(),
        make_task(),
    ]

    def source():

        if tasks:
            return tasks.pop(0)

        return None

    result = loop.run(
        source,
    )

    assert result.success is True
    assert result.status == "completed"

    assert result.tasks_processed == 3
    assert result.tasks_completed == 3
    assert result.tasks_failed == 0

    assert runner.calls == 3


def test_autonomous_loop_stops_with_kill_switch():

    autonomous_controller.stop()

    runner = FakeRunner()
    loop = AutonomousLoop(
        runner=runner,
    )

    result = loop.run(
        lambda: make_task(),
    )

    assert result.success is False
    assert result.status == "stopped"

    assert result.tasks_processed == 0
    assert runner.calls == 0

    autonomous_controller.start()


def test_autonomous_loop_counts_failed_tasks():

    autonomous_controller.start()

    class FailingRunner:

        def __init__(self):
            self.calls = 0

        def run(
            self,
            task,
            provider_name="lmstudio",
        ):

            self.calls += 1

            return AutonomousRunResult(
                success=False,
                status="rejected",
                attempts=1,
                error="test failure",
            )

    runner = FailingRunner()

    loop = AutonomousLoop(
        runner=runner,
    )

    tasks = [
        make_task(),
        make_task(),
    ]

    def source():

        if tasks:
            return tasks.pop(0)

        return None

    result = loop.run(
        source,
    )

    assert result.success is True
    assert result.status == "completed"

    assert result.tasks_processed == 2
    assert result.tasks_completed == 0
    assert result.tasks_failed == 2

    assert runner.calls == 2
