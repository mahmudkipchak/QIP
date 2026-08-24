from dataclasses import dataclass
from pathlib import Path

from backend.app.core.kernel import kernel

from backend.app.intelligence.self_model import (
    self_model,
)

from backend.app.intelligence.autonomous_audit import (
    AutonomousAuditLog,
)

from backend.app.intelligence.autonomous_controller import (
    autonomous_controller,
)

from backend.app.intelligence.autonomous_budget import (
    AutonomousBudget,
)

from backend.app.intelligence.autonomous_task import (
    AutonomousTask,
)

from backend.app.intelligence.patch_planner import (
    patch_planner,
)

from backend.app.intelligence.self_improvement_engine import (
    RepairResult,
    self_improvement_engine,
)

from backend.app.providers.provider_manager import (
    provider_manager,
)


@dataclass
class AutonomousRunResult:
    success: bool
    status: str
    attempts: int = 0
    error: str | None = None
    repair: RepairResult | None = None


class AutonomousRunner:
    """
    Controlled autonomous repair runner.

    Safety controls:

    - workspace boundary
    - provider validation
    - global task budget
    - per-task attempt budget
    """

    def __init__(
        self,
        max_tasks: int = 100,
        max_attempts_per_task: int = 3,
    ):

        self.budget = AutonomousBudget(
            max_tasks=max_tasks,
            max_attempts_per_task=(
                max_attempts_per_task
            ),
        )

    @property
    def remaining_tasks(self) -> int:
        return self.budget.remaining_tasks()

    @property
    def tasks_used(self) -> int:
        return self.budget.tasks_used

    @property
    def max_tasks(self) -> int:
        return self.budget.max_tasks

    def reset_budget(self):
        """
        Start a fresh autonomous session.
        """

        self.budget = AutonomousBudget(
            max_tasks=self.budget.max_tasks,
            max_attempts_per_task=(
                self.budget.max_attempts_per_task
            ),
        )

    def _audit(
        self,
        task: AutonomousTask,
        event: str,
        **data,
    ) -> None:
        """
        Write an autonomous audit event.

        Audit failures must never break the repair process.
        """

        try:
            audit_path = (
                Path(task.working_directory)
                / ".qip"
                / "autonomous_audit.jsonl"
            )

            audit = AutonomousAuditLog(
                audit_path,
            )

            audit.record(
                event,
                target_path=task.target_path,
                **data,
            )

        except Exception:
            # Audit is observational.
            # It must never become a repair dependency.
            pass

    def run(
        self,
        task: AutonomousTask,
        provider_name: str = "lmstudio",
    ) -> AutonomousRunResult:

        # -------------------------------------------------
        # GLOBAL KILL SWITCH
        # -------------------------------------------------

        try:
            autonomous_controller.check()
        except RuntimeError as exc:

            self._audit(
                task,
                "autonomous_stopped",
                provider=provider_name,
                error=str(exc),
            )

            return AutonomousRunResult(
                success=False,
                status="stopped",
                error=str(exc),
            )

        # -------------------------------------------------
        # SELF-MODEL DECISION POLICY
        # -------------------------------------------------

        model = self_model.build()

        if model["decision_policy"] == "restricted":

            self._audit(
                task,
                "autonomous_restricted",
                provider=provider_name,
                confidence=model["confidence"],
                confidence_signal=model["confidence_signal"],
                decision_policy=model["decision_policy"],
            )

            return AutonomousRunResult(
                success=False,
                status="restricted",
                error=(
                    "Autonomous execution is restricted "
                    "by the current self-model confidence."
                ),
            )

        # -------------------------------------------------
        # GLOBAL TASK BUDGET
        # -------------------------------------------------

        if not self.budget.acquire_task():

            self._audit(
                task,
                "budget_exhausted",
                provider=provider_name,
                tasks_used=self.tasks_used,
                max_tasks=self.max_tasks,
            )

            return AutonomousRunResult(
                success=False,
                status="budget_exhausted",
                error=(
                    "Global autonomous task budget "
                    "has been exhausted."
                ),
            )

        self._audit(
            task,
            "task_acquired",
            provider=provider_name,
            tasks_used=self.tasks_used,
            remaining_tasks=self.remaining_tasks,
        )

        try:

            kernel.start()

            # -------------------------------------------------
            # SAFETY: working directory
            # -------------------------------------------------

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

                return AutonomousRunResult(
                    success=False,
                    status="rejected_path",
                    error=(
                        "Target path escapes "
                        "the autonomous workspace."
                    ),
                )

            if not target.exists():

                return AutonomousRunResult(
                    success=False,
                    status="target_not_found",
                    error=(
                        f"Target file does not exist: "
                        f"{task.target_path}"
                    ),
                )

            # -------------------------------------------------
            # SAFETY: provider
            # -------------------------------------------------

            if not provider_manager.exists(
                provider_name
            ):

                return AutonomousRunResult(
                    success=False,
                    status="provider_not_found",
                    error=(
                        f"Provider '{provider_name}' "
                        "is not registered."
                    ),
                )

            provider = provider_manager.get(
                provider_name
            )

            # -------------------------------------------------
            # CONTROLLED REPAIR
            # -------------------------------------------------

            result = (
                self_improvement_engine.repair(
                    working_directory=(
                        task.working_directory
                    ),
                    provider=provider,
                    planner=patch_planner,
                    prompt=task.prompt,
                    source_code=task.source_code,
                    diagnosis=task.diagnosis,
                    target_path=task.target_path,
                    test_command=task.test_command,
                    max_attempts=min(
                        task.max_attempts,
                        self.budget.max_attempts_per_task,
                    ),
                    experience_context=(
                        task.experience_context
                    ),
                )
            )

            self._audit(
                task,
                "repair_finished",
                provider=provider_name,
                success=result.success,
                status=result.status,
                attempts=result.attempts,
                error=result.error,
                patch=(
                    {
                        "path": result.patch.path,
                        "line": result.patch.line,
                        "content": result.patch.content,
                    }
                    if result.patch is not None
                    else None
                ),
            )

            return AutonomousRunResult(
                success=result.success,
                status=result.status,
                attempts=result.attempts,
                error=result.error,
                repair=result,
            )

        except Exception as exc:

            self._audit(
                task,
                "runner_error",
                provider=provider_name,
                error=str(exc),
            )

            return AutonomousRunResult(
                success=False,
                status="runner_error",
                error=str(exc),
            )


autonomous_runner = AutonomousRunner()

