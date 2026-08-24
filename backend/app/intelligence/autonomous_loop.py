from dataclasses import dataclass
from typing import Callable

from backend.app.intelligence.autonomous_controller import (
    autonomous_controller,
)

from backend.app.intelligence.autonomous_runner import (
    AutonomousRunResult,
    autonomous_runner,
)

from backend.app.intelligence.autonomous_task import (
    AutonomousTask,
)

from backend.app.intelligence.autonomous_task_queue import (
    AutonomousTaskQueue,
)


@dataclass
class AutonomousLoopResult:
    success: bool
    status: str
    tasks_completed: int = 0
    tasks_failed: int = 0
    tasks_processed: int = 0
    last_result: AutonomousRunResult | None = None
    error: str | None = None


class AutonomousLoop:
    """
    Controlled autonomous task loop.

    Tasks may be supplied either by:

    - AutonomousTaskQueue
    - callable task source

    The loop stops on:

    - kill switch
    - budget exhaustion
    - task source exhaustion
    """

    def __init__(
        self,
        runner=autonomous_runner,
    ):
        self.runner = runner

    def run(
        self,
        task_source: (
            AutonomousTaskQueue
            | Callable[[], AutonomousTask | None]
        ),
        provider_name: str = "lmstudio",
    ) -> AutonomousLoopResult:

        completed = 0
        failed = 0
        processed = 0
        last_result = None

        while True:

            # ---------------------------------------------
            # KILL SWITCH
            # ---------------------------------------------

            if autonomous_controller.stopped:

                return AutonomousLoopResult(
                    success=False,
                    status="stopped",
                    tasks_completed=completed,
                    tasks_failed=failed,
                    tasks_processed=processed,
                    last_result=last_result,
                )

            # ---------------------------------------------
            # GET NEXT TASK
            # ---------------------------------------------

            if isinstance(
                task_source,
                AutonomousTaskQueue,
            ):

                task = task_source.get_next()

            else:

                task = task_source()

            if task is None:

                return AutonomousLoopResult(
                    success=True,
                    status="completed",
                    tasks_completed=completed,
                    tasks_failed=failed,
                    tasks_processed=processed,
                    last_result=last_result,
                )

            # ---------------------------------------------
            # RUN TASK
            # ---------------------------------------------

            result = self.runner.run(
                task,
                provider_name=provider_name,
            )

            last_result = result
            processed += 1

            # ---------------------------------------------
            # BUDGET
            # ---------------------------------------------

            if result.status == "budget_exhausted":

                return AutonomousLoopResult(
                    success=False,
                    status="budget_exhausted",
                    tasks_completed=completed,
                    tasks_failed=failed,
                    tasks_processed=processed,
                    last_result=result,
                )

            # ---------------------------------------------
            # STOP
            # ---------------------------------------------

            if result.status == "stopped":

                return AutonomousLoopResult(
                    success=False,
                    status="stopped",
                    tasks_completed=completed,
                    tasks_failed=failed,
                    tasks_processed=processed,
                    last_result=result,
                )

            # ---------------------------------------------
            # RESULT
            # ---------------------------------------------

            if result.success:

                completed += 1

            else:

                failed += 1


autonomous_loop = AutonomousLoop()
