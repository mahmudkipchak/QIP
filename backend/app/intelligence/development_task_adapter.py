from backend.app.intelligence.development_planner import (
    DevelopmentTask,
)

from backend.app.intelligence.autonomous_task import (
    AutonomousTask,
)

from backend.app.intelligence.autonomous_task_producer import (
    autonomous_task_producer,
)


class DevelopmentTaskAdapter:
    """
    Converts an approved DevelopmentTask into a
    validated AutonomousTask.

    This layer does NOT execute the task.
    """

    def to_autonomous_task(
        self,
        task: DevelopmentTask,
        working_directory: str,
        source_code: str,
        target_path: str,
        test_command: str,
    ) -> AutonomousTask:

        if task.status != "approved":
            raise ValueError(
                "Only approved development tasks "
                "can become autonomous tasks."
            )

        diagnosis = {
            "title": task.title,
            "objective": task.objective,
            "capability": task.capability,
            "gap_type": task.gap_type,
            "why": task.why,
            "expected_benefit": task.expected_benefit,
            "priority": task.priority,
            "risk": task.risk,
            "dependencies": list(
                task.dependencies
            ),
            "files": list(
                task.files
            ),
            "implementation_plan": list(
                task.implementation_plan
            ),
            "test_plan": list(
                task.test_plan
            ),
            "rollback_plan": list(
                task.rollback_plan
            ),
            "evidence": list(
                task.evidence
            ),
        }

        prompt = (
            f"Development task: {task.title}\n\n"
            f"Objective:\n{task.objective}\n\n"
            f"Why:\n{task.why}\n\n"
            f"Expected benefit:\n"
            f"{task.expected_benefit}\n\n"
            f"Implementation plan:\n"
            + "\n".join(
                f"- {item}"
                for item in task.implementation_plan
            )
            + "\n\n"
            f"Test plan:\n"
            + "\n".join(
                f"- {item}"
                for item in task.test_plan
            )
            + "\n\n"
            f"Rollback plan:\n"
            + "\n".join(
                f"- {item}"
                for item in task.rollback_plan
            )
        )

        return autonomous_task_producer.create_repair_task(
            working_directory=working_directory,
            source_code=source_code,
            diagnosis=diagnosis,
            target_path=target_path,
            prompt=prompt,
            test_command=test_command,
            max_attempts=3,
        )


development_task_adapter = (
    DevelopmentTaskAdapter()
)
