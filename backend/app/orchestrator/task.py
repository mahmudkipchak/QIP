from dataclasses import dataclass

from backend.app.intelligence.execution_plan import ExecutionPlan


@dataclass
class Task:
    """
    Runtime task.

    ExecutionPlan is immutable planning.

    Task is runtime state.
    """

    plan: ExecutionPlan

    provider: str | None = None