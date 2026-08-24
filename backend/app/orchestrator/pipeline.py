from typing import Callable

from backend.app.orchestrator.task import Task


class Pipeline:
    """
    QIP execution pipeline.
    """

    def __init__(self):
        self._steps: list[Callable[[Task], Task]] = []

    def add_step(
        self,
        step: Callable[[Task], Task],
    ):
        self._steps.append(step)

    def run(
        self,
        task: Task,
    ) -> Task:

        for step in self._steps:
            task = step(task)

        return task


pipeline = Pipeline()