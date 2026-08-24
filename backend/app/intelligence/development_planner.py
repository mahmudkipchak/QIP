from dataclasses import dataclass, field

from backend.app.intelligence.improvement_analyzer import (
    ImprovementCandidate,
    improvement_analyzer,
)
from backend.app.intelligence.capability_gap import CapabilityGap


@dataclass(slots=True)
class DevelopmentTask:
    title: str
    objective: str
    priority: float
    evidence: list[str] = field(
        default_factory=list,
    )
    status: str = "proposed"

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


@dataclass(slots=True)
class DevelopmentPlan:
    success: bool
    tasks: list[DevelopmentTask] = field(
        default_factory=list,
    )
    error: str | None = None


class DevelopmentPlanner:
    """
    Converts improvement candidates and capability gaps
    into an ordered development plan.

    This layer does NOT modify source code.
    """

    def build(
        self,
        limit: int = 10,
    ) -> DevelopmentPlan:

        try:

            analysis = improvement_analyzer.analyze(
                limit=50,
            )

            if not analysis.success:
                return DevelopmentPlan(
                    success=False,
                    error=analysis.error,
                )

            candidates = analysis.candidates[:limit]

            tasks = []

            for candidate in candidates:

                tasks.append(
                    DevelopmentTask(
                        title=candidate.title,
                        objective=candidate.reason,
                        priority=candidate.priority,
                        evidence=list(
                            candidate.evidence
                        ),
                    )
                )

            tasks.sort(
                key=lambda task: (
                    -task.priority,
                    task.title.lower(),
                )
            )

            return DevelopmentPlan(
                success=True,
                tasks=tasks,
            )

        except Exception as exc:

            return DevelopmentPlan(
                success=False,
                error=str(exc),
            )

    def build_from_gaps(
        self,
        gaps: list[CapabilityGap],
        limit: int = 10,
        files_by_capability: dict[str, list[str]] | None = None,
        implementation_plan_by_capability: dict[str, list[str]] | None = None,
        test_plan_by_capability: dict[str, list[str]] | None = None,
        rollback_plan_by_capability: dict[str, list[str]] | None = None,
    ) -> DevelopmentPlan:

        if limit < 1:
            return DevelopmentPlan(
                success=True,
                tasks=[],
            )

        action_by_type = {
            "missing":
                "Implement missing capability.",

            "weak":
                "Strengthen capability reliability.",

            "broken":
                "Restore functional capability.",

            "outdated":
                "Update capability to the current baseline.",

            "improvable":
                "Improve measured capability performance.",

            "opportunity":
                "Evaluate potential new capability.",
        }

        benefit_by_type = {
            "missing":
                "Restore missing capability coverage.",

            "weak":
                "Increase capability reliability.",

            "broken":
                "Restore functional capability.",

            "outdated":
                "Bring capability closer to the current baseline.",

            "improvable":
                "Improve measured capability performance.",

            "opportunity":
                "Evaluate potential new capability.",
        }

        tasks = []

        files_by_capability = (
            files_by_capability or {}
        )

        implementation_plan_by_capability = (
            implementation_plan_by_capability or {}
        )

        test_plan_by_capability = (
            test_plan_by_capability or {}
        )

        rollback_plan_by_capability = (
            rollback_plan_by_capability or {}
        )

        for gap in gaps[:limit]:

            objective = action_by_type.get(
                gap.type,
                "Investigate capability gap.",
            )

            expected_benefit = benefit_by_type.get(
                gap.type,
                "Improve capability state.",
            )

            why = ""

            if gap.evidence:
                why = (
                    "Capability gap detected from "
                    "structured evidence."
                )

            task = DevelopmentTask(
                title=(
                    f"{gap.type.capitalize()}: "
                    f"{gap.capability}"
                ),
                objective=objective,
                priority=gap.priority,
                evidence=[
                    str(item)
                    for item in gap.evidence
                ],
                status="proposed",
                gap_type=gap.type,
                capability=gap.capability,
                why=why,
                expected_benefit=expected_benefit,
                risk=round(
                    1.0 - gap.confidence,
                    6,
                ),
                dependencies=[],
                files=list(
                    files_by_capability.get(
                        gap.capability,
                        [],
                    )
                ),
                implementation_plan=list(
                    implementation_plan_by_capability.get(
                        gap.capability,
                        [],
                    )
                ),
                test_plan=list(
                    test_plan_by_capability.get(
                        gap.capability,
                        [],
                    )
                ),
                rollback_plan=list(
                    rollback_plan_by_capability.get(
                        gap.capability,
                        [],
                    )
                ),
            )

            tasks.append(task)

        tasks.sort(
            key=lambda task: (
                -task.priority,
                task.title.lower(),
            )
        )

        return DevelopmentPlan(
            success=True,
            tasks=tasks,
        )


development_planner = DevelopmentPlanner()





