def test_autonomous_queue_task_enters_supervisor():

    from backend.app.intelligence.autonomous_task import (
        AutonomousTask,
    )
    from backend.app.intelligence.autonomous_task_queue import (
        AutonomousTaskQueue,
    )
    from backend.app.intelligence.autonomous_supervisor import (
        AutonomousSupervisor,
    )


    class FakeLoop:

        def __init__(self):
            self.received_task = None

        def run(
            self,
            task_source,
            provider_name="lmstudio",
        ):
            self.received_task = task_source()

            from backend.app.intelligence.autonomous_loop import (
                AutonomousLoopResult,
            )

            return AutonomousLoopResult(
                success=True,
                status="completed",
                tasks_completed=1,
                tasks_failed=0,
                tasks_processed=1,
            )


    class FakeProducer:
        pass


    task = AutonomousTask(
        working_directory="C:/Projects/QIP",
        source_code="example source",
        diagnosis={
            "capability": "reasoning",
        },
        target_path="backend/app/intelligence/example.py",
        prompt="Improve reasoning.",
        test_command="python -m pytest -q",
        max_attempts=1,
        experience_context="",
    )

    queue = AutonomousTaskQueue()
    queue.add(task)

    fake_loop = FakeLoop()

    supervisor = AutonomousSupervisor(
        loop=fake_loop,
        producer=FakeProducer(),
    )

    result = supervisor.run(
        queue=queue,
        provider_name="lmstudio",
    )

    assert result.success is True
    assert result.status == "completed"
    assert result.tasks_completed == 1
    assert result.tasks_failed == 0

    assert fake_loop.received_task is task
    assert queue.empty is True
