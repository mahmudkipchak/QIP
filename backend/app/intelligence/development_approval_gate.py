from dataclasses import dataclass

from backend.app.intelligence.development_planner import (
    DevelopmentTask,
)


@dataclass(slots=True)
class DevelopmentApprovalDecision:
    approved: bool
    status: str
    reason: str | None = None


class DevelopmentApprovalGate:
    """
    Human approval boundary for autonomous development.

    The gate evaluates the current task state but does not
    modify the DevelopmentTask and does not execute code.

    A proposed task remains pending until an external actor
    explicitly changes its status to approved.
    """

    def evaluate(
        self,
        task: DevelopmentTask,
    ) -> DevelopmentApprovalDecision:

        if not isinstance(
            task,
            DevelopmentTask,
        ):
            raise TypeError(
                "task must be a DevelopmentTask."
            )

        if task.status == "approved":

            return DevelopmentApprovalDecision(
                approved=True,
                status="approved",
                reason="Development task has been approved.",
            )

        if task.status == "rejected":

            return DevelopmentApprovalDecision(
                approved=False,
                status="rejected",
                reason="Development task has been rejected.",
            )

        if task.status == "completed":

            return DevelopmentApprovalDecision(
                approved=False,
                status="completed",
                reason=(
                    "Completed development tasks cannot "
                    "enter autonomous execution."
                ),
            )

        if task.status == "proposed":

            return DevelopmentApprovalDecision(
                approved=False,
                status="pending",
                reason=(
                    "Development task requires explicit "
                    "approval before autonomous execution."
                ),
            )

        raise ValueError(
            f"Unsupported development task status: "
            f"{task.status}"
        )


development_approval_gate = DevelopmentApprovalGate()
