from collections import deque

from backend.app.intelligence.autonomous_task import (
    AutonomousTask,
)


class AutonomousTaskQueue:
    """
    FIFO queue for controlled autonomous tasks.
    """

    def __init__(self):
        self._queue = deque()

    def add(
        self,
        task: AutonomousTask,
    ) -> None:

        if not isinstance(
            task,
            AutonomousTask,
        ):
            raise TypeError(
                "Only AutonomousTask instances "
                "can be added to the queue."
            )

        self._queue.append(task)

    def get_next(
        self,
    ) -> AutonomousTask | None:

        if not self._queue:
            return None

        return self._queue.popleft()

    def peek(
        self,
    ) -> AutonomousTask | None:

        if not self._queue:
            return None

        return self._queue[0]

    @property
    def size(self) -> int:
        return len(self._queue)

    @property
    def empty(self) -> bool:
        return not self._queue

    def clear(self) -> None:
        self._queue.clear()


autonomous_task_queue = AutonomousTaskQueue()
