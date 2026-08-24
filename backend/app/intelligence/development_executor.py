from dataclasses import dataclass

from backend.app.intelligence.development_planner import (
    DevelopmentTask,
)
from backend.app.intelligence.development_task_queue import (
    DevelopmentTaskQueue,
)


@dataclass(slots=True)
class DevelopmentExecutionResult:
    success: bool
    status: str
    task: DevelopmentTask | None = None
    error: str | None = None


class DevelopmentExecutor:
    """
    Executes one validated self-development task.

    Current stage:
    - consumes approved tasks
    - does NOT modify source code
    - does NOT execute shell commands
    - returns a controlled execution result

    Actual autonomous implementation comes later.
    """

    def execute(
        self,
        queue: DevelopmentTaskQueue,
    ) -> DevelopmentExecutionResult:

        task = queue.get_next()

        if task is None:
            return DevelopmentExecutionResult(
                success=False,
                status="queue_empty",
                error="No development task available.",
            )

        if task.status != "approved":
            return DevelopmentExecutionResult(
                success=False,
                status="rejected",
                task=task,
                error=(
                    "Development task is not approved."
                ),
            )

        return DevelopmentExecutionResult(
            success=True,
            status="accepted",
            task=task,
        )


development_executor = DevelopmentExecutor()
