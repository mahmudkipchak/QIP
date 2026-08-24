from backend.app.intelligence.development_planner import (
    DevelopmentTask,
)


class DevelopmentTaskValidator:
    """
    Validates proposed self-development tasks
    before autonomous execution.

    This layer does NOT execute or modify code.
    """

    def validate(
        self,
        task: DevelopmentTask,
    ) -> None:

        if not isinstance(
            task,
            DevelopmentTask,
        ):
            raise TypeError(
                "task must be a DevelopmentTask."
            )

        if not task.title.strip():
            raise ValueError(
                "Development task title cannot be empty."
            )

        if not task.objective.strip():
            raise ValueError(
                "Development task objective cannot be empty."
            )

        if not 0.0 <= task.priority <= 1.0:
            raise ValueError(
                "Development task priority must be between 0 and 1."
            )

        if not task.evidence:
            raise ValueError(
                "Development task must contain evidence."
            )

        if task.status not in {
            "proposed",
            "approved",
            "completed",
            "rejected",
        }:
            raise ValueError(
                f"Unsupported development task status: "
                f"{task.status}"
            )


development_task_validator = DevelopmentTaskValidator()
