from backend.app.intelligence.autonomous_loop import (
    AutonomousLoopResult,
)

from backend.app.intelligence.autonomous_supervisor import (
    AutonomousSupervisor,
)

from backend.app.intelligence.autonomous_task import (
    AutonomousTask,
)

from backend.app.intelligence.autonomous_task_queue import (
    AutonomousTaskQueue,
)

from backend.app.intelligence.autonomous_runner import (
    AutonomousRunResult,
)


class FakeLoop:

    def __init__(self):
        self.calls = 0

    def run(
        self,
        task_source,
        provider_name="lmstudio",
    ):

        self.calls += 1

        task = task_source()

        if task is None:
            return AutonomousLoopResult(
                success=True,
                status="completed",
            )

        return AutonomousLoopResult(
            success=True,
            status="completed",
            tasks_completed=1,
            tasks_processed=1,
            last_result=AutonomousRunResult(
                success=True,
                status="repaired",
                attempts=1,
            ),
        )


class FakeProducer:

    def __init__(self):
        self.created = 0
        self.enqueued = 0

    def create_repair_task(
        self,
        **kwargs,
    ):

        self.created += 1

        return AutonomousTask(
            working_directory=(
                kwargs["working_directory"]
            ),
            source_code=(
                kwargs["source_code"]
            ),
            diagnosis=(
                kwargs["diagnosis"]
            ),
            target_path=(
                kwargs["target_path"]
            ),
            prompt=(
                kwargs["prompt"]
            ),
            test_command=(
                kwargs["test_command"]
            ),
            max_attempts=(
                kwargs["max_attempts"]
            ),
        )

    def enqueue(
        self,
        queue,
        task,
    ):

        self.enqueued += 1
        queue.add(task)


def make_task():

    return AutonomousTask(
        working_directory=".",
        source_code="print('test')",
        diagnosis={},
        target_path="broken.py",
        prompt="Repair the program.",
        test_command="python broken.py",
        max_attempts=3,
    )


def test_supervisor_processes_queue():

    queue = AutonomousTaskQueue()

    queue.add(
        make_task()
    )

    loop = FakeLoop()

    producer = FakeProducer()

    supervisor = AutonomousSupervisor(
        loop=loop,
        producer=producer,
    )

    result = supervisor.run(
        queue,
        max_cycles=10,
    )

    assert result.success is True
    assert result.status == "completed"

    assert result.cycles == 1
    assert result.tasks_completed == 1
    assert result.tasks_failed == 0

    assert loop.calls == 1
    assert queue.empty is True


def test_supervisor_stops_at_cycle_limit():

    queue = AutonomousTaskQueue()

    queue.add(
        make_task()
    )

    class EndlessLoop:

        def run(
            self,
            task_source,
            provider_name="lmstudio",
        ):

            task_source()

            return AutonomousLoopResult(
                success=False,
                status="completed",
                tasks_failed=1,
                tasks_processed=1,
            )

    supervisor = AutonomousSupervisor(
        loop=EndlessLoop(),
        producer=FakeProducer(),
    )

    result = supervisor.run(
        queue,
        max_cycles=1,
        max_retries_per_task=0,
    )

    assert result.status == "completed"
    assert result.cycles == 1


def test_supervisor_validates_cycle_limit():

    supervisor = AutonomousSupervisor()

    queue = AutonomousTaskQueue()

    try:
        supervisor.run(
            queue,
            max_cycles=0,
        )
    except ValueError as exc:
        assert "max_cycles" in str(exc)
    else:
        raise AssertionError(
            "Expected ValueError."
        )
