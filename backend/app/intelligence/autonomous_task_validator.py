from pathlib import Path

from backend.app.intelligence.autonomous_task import AutonomousTask


class AutonomousTaskValidator:
    """
    Validates autonomous tasks before they enter the queue.
    """

    def validate(self, task: AutonomousTask) -> None:

        if not isinstance(task, AutonomousTask):
            raise TypeError(
                "Only AutonomousTask instances are allowed."
            )

        if not task.working_directory:
            raise ValueError(
                "Working directory is required."
            )

        if not task.target_path:
            raise ValueError(
                "Target path is required."
            )

        if not task.prompt:
            raise ValueError(
                "Task prompt is required."
            )

        base = Path(
            task.working_directory
        ).resolve()

        target = (
            base / task.target_path
        ).resolve()

        if (
            base != target
            and base not in target.parents
        ):
            raise ValueError(
                "Task target escapes the working directory."
            )

        if task.max_attempts < 1:
            raise ValueError(
                "max_attempts must be at least 1."
            )

        if not task.test_command:
            raise ValueError(
                "Test command is required."
            )

    def is_valid(self, task: AutonomousTask) -> bool:

        try:
            self.validate(task)
            return True
        except (TypeError, ValueError):
            return False


autonomous_task_validator = AutonomousTaskValidator()
