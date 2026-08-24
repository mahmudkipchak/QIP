from dataclasses import dataclass
import time


@dataclass
class AutonomousBudget:
    """
    Global safety budget for autonomous execution.
    """

    max_tasks: int = 100
    max_attempts_per_task: int = 3

    tasks_used: int = 0

    def __post_init__(self):
        if self.max_tasks < 1:
            raise ValueError(
                "max_tasks must be at least 1."
            )

        if self.max_attempts_per_task < 1:
            raise ValueError(
                "max_attempts_per_task must be at least 1."
            )

    @property
    def exhausted(self) -> bool:
        return self.tasks_used >= self.max_tasks

    def acquire_task(self) -> bool:
        """
        Reserve one autonomous task.

        Returns False when the global task budget
        has already been exhausted.
        """

        if self.exhausted:
            return False

        self.tasks_used += 1

        return True

    def remaining_tasks(self) -> int:
        return max(
            0,
            self.max_tasks - self.tasks_used,
        )
