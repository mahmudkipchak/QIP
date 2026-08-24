from backend.app.intelligence.autonomous_task import (
    AutonomousTask,
)

from backend.app.intelligence.autonomous_task_queue import (
    AutonomousTaskQueue,
)

from backend.app.intelligence.autonomous_task_validator import (
    autonomous_task_validator,
)

from backend.app.intelligence.repair_experience_retriever import (
    repair_experience_retriever,
)


class AutonomousTaskProducer:
    """
    Produces controlled autonomous tasks.

    The producer creates and validates tasks.

    Previous repair experience is automatically retrieved
    from the current diagnosis and attached to repair tasks.
    """

    def create_verification_task(
        self,
        working_directory: str,
        source_code: str,
        target_path: str,
        test_command: str,
    ) -> AutonomousTask:

        task = AutonomousTask(
            working_directory=working_directory,
            source_code=source_code,
            diagnosis={},
            target_path=target_path,
            prompt=(
                "Verify that the repaired program "
                "still works correctly."
            ),
            test_command=test_command,
            max_attempts=1,
            experience_context="",
        )

        autonomous_task_validator.validate(task)

        return task

    def create_repair_task(
        self,
        working_directory: str,
        source_code: str,
        diagnosis: dict,
        target_path: str,
        prompt: str,
        test_command: str,
        max_attempts: int = 3,
        experience_context: str | None = None,
    ) -> AutonomousTask:

        if experience_context is None:

            experience_context = (
                repair_experience_retriever
                .build_context(
                    diagnosis=diagnosis,
                )
            )

        task = AutonomousTask(
            working_directory=working_directory,
            source_code=source_code,
            diagnosis=diagnosis,
            target_path=target_path,
            prompt=prompt,
            test_command=test_command,
            max_attempts=max_attempts,
            experience_context=experience_context,
        )

        autonomous_task_validator.validate(task)

        return task

    def enqueue(
        self,
        queue: AutonomousTaskQueue,
        task: AutonomousTask,
    ) -> None:

        autonomous_task_validator.validate(task)

        queue.add(task)


autonomous_task_producer = AutonomousTaskProducer()
