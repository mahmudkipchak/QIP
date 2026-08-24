from backend.app.intelligence.autonomous_controller import (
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

from backend.app.intelligence.autonomous_task_queue import (
    AutonomousTaskQueue,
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


def make_task(
    name: str,
) -> AutonomousTask:

    return AutonomousTask(
        working_directory=".",
        source_code="print('test')",
        diagnosis={},
        target_path=f"{name}.py",
        prompt=f"Repair {name}.",
        test_command=f"python {name}.py",
    )


def test_autonomous_loop_consumes_task_queue():

    autonomous_controller.start()

    queue = AutonomousTaskQueue()

    queue.add(make_task("first"))
    queue.add(make_task("second"))
    queue.add(make_task("third"))

    runner = FakeRunner()

    loop = AutonomousLoop(
        runner=runner,
    )

    result = loop.run(
        queue,
    )

    assert result.success is True
    assert result.status == "completed"

    assert result.tasks_processed == 3
    assert result.tasks_completed == 3
    assert result.tasks_failed == 0

    assert runner.calls == 3
    assert queue.empty is True
