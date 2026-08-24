from dataclasses import dataclass, field

from backend.app.intelligence.development_planner import (
    DevelopmentTask,
)


@dataclass(slots=True)
class DevelopmentSpecification:
    title: str
    objective: str
    priority: float
    scope: str
    acceptance_criteria: list[str] = field(
        default_factory=list,
    )
    evidence: list[str] = field(
        default_factory=list,
    )

    gap_type: str | None = None
    capability: str | None = None

    why: str = ""
    expected_benefit: str = ""

    risk: float = 0.0

    dependencies: list[str] = field(
        default_factory=list,
    )

    files: list[str] = field(
        default_factory=list,
    )

    implementation_plan: list[str] = field(
        default_factory=list,
    )

    test_plan: list[str] = field(
        default_factory=list,
    )

    rollback_plan: list[str] = field(
        default_factory=list,
    )


class DevelopmentSpecificationBuilder:
    """
    Converts a proposed development task into a
    concrete technical specification.

    This layer does NOT modify source code.
    """

    def build(
        self,
        task: DevelopmentTask,
    ) -> DevelopmentSpecification:

        if task.status != "approved":
            raise ValueError(
                "Only approved development tasks "
                "can be specified."
            )

        acceptance_criteria = [
            "Identify the affected QIP component.",
            "Determine the root cause.",
            "Propose a minimal safe improvement.",
            "Add or update regression tests.",
            "Verify that existing tests remain passing.",
        ]

        return DevelopmentSpecification(
            title=task.title,
            objective=task.objective,
            priority=task.priority,
            scope=(
                "Analyze the QIP codebase and determine "
                "the smallest safe implementation that "
                "addresses the identified weakness."
            ),
            acceptance_criteria=acceptance_criteria,
            evidence=list(task.evidence),
            gap_type=task.gap_type,
            capability=task.capability,
            why=task.why,
            expected_benefit=task.expected_benefit,
            risk=task.risk,
            dependencies=list(
                task.dependencies
            ),
            files=list(
                task.files
            ),
            implementation_plan=list(
                task.implementation_plan
            ),
            test_plan=list(
                task.test_plan
            ),
            rollback_plan=list(
                task.rollback_plan
            ),
        )


development_specification_builder = (
    DevelopmentSpecificationBuilder()
)

