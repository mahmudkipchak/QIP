from backend.app.intelligence.development_planner import (
    DevelopmentTask,
)
from backend.app.intelligence.development_task_validator import (
    development_task_validator,
)


class DevelopmentTaskQueue:
    """
    Queue for validated QIP self-development tasks.

    Only approved tasks can enter the queue.
    """

    def __init__(self):
        self._tasks: list[DevelopmentTask] = []

    @property
    def empty(self) -> bool:
        return len(self._tasks) == 0

    @property
    def size(self) -> int:
        return len(self._tasks)

    def add(
        self,
        task: DevelopmentTask,
    ) -> None:

        development_task_validator.validate(
            task
        )

        if task.status != "approved":
            raise ValueError(
                "Only approved development tasks "
                "can enter the queue."
            )

        self._tasks.append(task)

    def get_next(
        self,
    ) -> DevelopmentTask | None:

        if not self._tasks:
            return None

        return self._tasks.pop(0)

    def clear(self) -> None:
        self._tasks.clear()


development_task_queue = DevelopmentTaskQueue()
