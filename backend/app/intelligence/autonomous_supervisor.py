from dataclasses import dataclass

from backend.app.intelligence.autonomous_controller import (
    autonomous_controller,
)

from backend.app.intelligence.autonomous_loop import (
    AutonomousLoop,
    AutonomousLoopResult,
)

from backend.app.intelligence.autonomous_task import (
    AutonomousTask,
)

from backend.app.intelligence.autonomous_task_producer import (
    autonomous_task_producer,
)

from backend.app.intelligence.autonomous_task_queue import (
    AutonomousTaskQueue,
)


@dataclass
class AutonomousSupervisorResult:
    success: bool
    status: str
    cycles: int = 0
    tasks_completed: int = 0
    tasks_failed: int = 0
    retries_created: int = 0
    last_result: AutonomousLoopResult | None = None
    error: str | None = None


class AutonomousSupervisor:
    """
    Supervises the autonomous task lifecycle.

    Queue
        ↓
    Loop
        ↓
    Result
        ↓
    Retry Producer
        ↓
    Queue

    The supervisor never executes arbitrary commands itself.
    """

    def __init__(
        self,
        loop=None,
        producer=autonomous_task_producer,
    ):
        self.loop = loop or AutonomousLoop()
        self.producer = producer

    def run(
        self,
        queue: AutonomousTaskQueue,
        provider_name: str = "lmstudio",
        max_cycles: int = 100,
        max_retries_per_task: int = 2,
    ) -> AutonomousSupervisorResult:

        if max_cycles < 1:
            raise ValueError(
                "max_cycles must be at least 1."
            )

        if max_retries_per_task < 0:
            raise ValueError(
                "max_retries_per_task cannot be negative."
            )

        cycles = 0
        completed = 0
        failed = 0
        retries = 0
        last_result = None

        while not queue.empty:

            if cycles >= max_cycles:

                return AutonomousSupervisorResult(
                    success=False,
                    status="cycle_limit",
                    cycles=cycles,
                    tasks_completed=completed,
                    tasks_failed=failed,
                    retries_created=retries,
                    last_result=last_result,
                    error=(
                        "Autonomous supervisor cycle "
                        "limit has been reached."
                    ),
                )

            if autonomous_controller.stopped:

                return AutonomousSupervisorResult(
                    success=False,
                    status="stopped",
                    cycles=cycles,
                    tasks_completed=completed,
                    tasks_failed=failed,
                    retries_created=retries,
                    last_result=last_result,
                )

            task = queue.get_next()

            if task is None:
                break

            # -------------------------------------------------
            # Execute exactly ONE queued task.
            # -------------------------------------------------

            current_task = task

            def task_source():
                nonlocal current_task

                if current_task is None:
                    return None

                result = current_task
                current_task = None

                return result

            loop_result = self.loop.run(
                task_source=task_source,
                provider_name=provider_name,
            )

            cycles += 1
            last_result = loop_result

            completed += loop_result.tasks_completed
            failed += loop_result.tasks_failed

            # -------------------------------------------------
            # Global stop / budget.
            # -------------------------------------------------

            if loop_result.status == "stopped":

                return AutonomousSupervisorResult(
                    success=False,
                    status="stopped",
                    cycles=cycles,
                    tasks_completed=completed,
                    tasks_failed=failed,
                    retries_created=retries,
                    last_result=loop_result,
                )

            if loop_result.status == "budget_exhausted":

                return AutonomousSupervisorResult(
                    success=False,
                    status="budget_exhausted",
                    cycles=cycles,
                    tasks_completed=completed,
                    tasks_failed=failed,
                    retries_created=retries,
                    last_result=loop_result,
                )

            # -------------------------------------------------
            # Successful task.
            # -------------------------------------------------

            if loop_result.success:
                continue

            # -------------------------------------------------
            # Bounded retry.
            # -------------------------------------------------

            if (
                task.max_attempts <= 1
                or retries >= max_retries_per_task
            ):
                continue

            feedback = (
                "\n\nPrevious autonomous repair failed."
            )

            if (
                loop_result.last_result is not None
                and loop_result.last_result.repair is not None
            ):

                repair = (
                    loop_result
                    .last_result
                    .repair
                )

                if repair.tests_output:

                    feedback += (
                        "\n\nTest feedback:\n"
                        f"{repair.tests_output}"
                    )

                if repair.error:

                    feedback += (
                        "\n\nRepair error:\n"
                        f"{repair.error}"
                    )

            retry_task = (
                self.producer.create_repair_task(
                    working_directory=(
                        task.working_directory
                    ),
                    source_code=(
                        task.source_code
                    ),
                    diagnosis=(
                        task.diagnosis
                    ),
                    target_path=(
                        task.target_path
                    ),
                    prompt=(
                        task.prompt
                        + feedback
                    ),
                    test_command=(
                        task.test_command
                    ),
                    max_attempts=(
                        task.max_attempts
                    ),
                )
            )

            self.producer.enqueue(
                queue,
                retry_task,
            )

            retries += 1

        return AutonomousSupervisorResult(
            success=True,
            status="completed",
            cycles=cycles,
            tasks_completed=completed,
            tasks_failed=failed,
            retries_created=retries,
            last_result=last_result,
        )


autonomous_supervisor = AutonomousSupervisor()
