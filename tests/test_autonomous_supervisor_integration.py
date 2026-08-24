def test_supervisor_uses_real_autonomous_loop_with_controlled_runner():

    from backend.app.intelligence.autonomous_task import (
        AutonomousTask,
    )
    from backend.app.intelligence.autonomous_task_queue import (
        AutonomousTaskQueue,
    )
    from backend.app.intelligence.autonomous_supervisor import (
        AutonomousSupervisor,
    )
    from backend.app.intelligence.autonomous_loop import (
        AutonomousLoop,
        AutonomousLoopResult,
    )


    class ControlledRunner:

        def __init__(self):
            self.received_task = None

        def run(
            self,
            task,
            provider_name="lmstudio",
        ):

            self.received_task = task

            return __import__(
                "backend.app.intelligence.autonomous_runner",
                fromlist=["AutonomousRunResult"],
            ).AutonomousRunResult(
                success=True,
                status="completed",
                attempts=1,
                error=None,
                repair=object(),
            )


    task = AutonomousTask(
        working_directory="C:/Projects/QIP",
        source_code="controlled source",
        diagnosis={
            "capability": "reasoning",
        },
        target_path="backend/app/intelligence/example.py",
        prompt="Controlled autonomous development test.",
        test_command="python -m pytest -q",
        max_attempts=1,
        experience_context="",
    )

    queue = AutonomousTaskQueue()
    queue.add(task)

    runner = ControlledRunner()
    loop = AutonomousLoop(
        runner=runner,
    )

    supervisor = AutonomousSupervisor(
        loop=loop,
    )

    result = supervisor.run(
        queue=queue,
        provider_name="lmstudio",
    )

    assert result.success is True
    assert result.status == "completed"
    assert result.cycles == 1
    assert result.tasks_completed == 1
    assert result.tasks_failed == 0

    assert runner.received_task is task
    assert queue.empty is True
