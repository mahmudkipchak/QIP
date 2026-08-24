import inspect
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path

from backend.app.intelligence.patch_planner import Patch
from backend.app.intelligence.repair_experience_retriever import (
    repair_experience_retriever,
)
from backend.app.memory.experience_memory import experience_memory
from backend.app.tools.execution_context import ExecutionContext
from backend.app.tools.patch_engine import patch_engine


@dataclass
class ImprovementResult:
    success: bool
    status: str
    tests_output: str = ""
    error: str | None = None
    patch: Patch | None = None


@dataclass
class RepairResult:
    success: bool
    status: str
    attempts: int
    tests_output: str = ""
    error: str | None = None
    patch: Patch | None = None
    failed_patches: list[dict] | None = None
    experience_id: int | None = None


class SelfImprovementEngine:
    """
    Controlled self-improvement and iterative repair engine.

    Candidates are tested before acceptance.

    Failed candidates are restored.

    Every completed repair produces one persistent
    Experience Memory record.

    No automatic Git commit is performed.
    """

    def _git(
        self,
        working_directory: str,
        command: str,
    ):

        return subprocess.run(
            f"git {command}",
            shell=True,
            capture_output=True,
            text=True,
            cwd=working_directory,
        )

    def _snapshot(
        self,
        working_directory: str,
    ) -> str | None:

        result = self._git(
            working_directory,
            "rev-parse HEAD",
        )

        if result.returncode != 0:
            return None

        return result.stdout.strip()

    def _tests(
        self,
        working_directory: str,
        command: str,
    ):

        return subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            cwd=working_directory,
        )

    def _planner_supports_experience(
        self,
        planner,
    ) -> bool:

        try:
            signature = inspect.signature(
                planner.plan
            )

            return (
                "experience_context"
                in signature.parameters
            )

        except (
            TypeError,
            ValueError,
        ):
            return False

    def _plan(
        self,
        planner,
        provider,
        prompt,
        source_code,
        diagnosis,
        target_path,
        experience_context,
    ):

        kwargs = {
            "provider": provider,
            "prompt": prompt,
            "source_code": source_code,
            "diagnosis": diagnosis,
            "target_path": target_path,
        }

        if self._planner_supports_experience(
            planner
        ):
            kwargs[
                "experience_context"
            ] = experience_context

        return planner.plan(
            **kwargs
        )

    def _save_experience(
        self,
        diagnosis: dict,
        target_path: str,
        attempts: int,
        failed_patches: list[dict],
        successful_patch: Patch | None,
        test_output: str,
    ) -> int | None:

        error_type = str(
            diagnosis.get(
                "error_type",
                "UnknownError",
            )
        )

        error_message = str(
            diagnosis.get(
                "message",
                "",
            )
        )

        try:

            return experience_memory.save(
                error_type=error_type,
                error_message=error_message,
                diagnosis=diagnosis,
                target_path=target_path,
                attempts=attempts,
                failed_patches=failed_patches,
                successful_patch=(
                    asdict(successful_patch)
                    if successful_patch is not None
                    else None
                ),
                test_output=test_output,
            )

        except Exception:
            # Memory failure must never destroy
            # the repair result itself.
            return None

    def improve(
        self,
        working_directory: str,
        patch: Patch,
        test_command: str,
    ) -> ImprovementResult:

        try:

            base = Path(
                working_directory
            ).resolve()

            target = (
                base / patch.path
            ).resolve()

            if (
                base != target
                and base not in target.parents
            ):
                return ImprovementResult(
                    success=False,
                    status="rejected",
                    error=(
                        "Patch path escapes "
                        "the working directory."
                    ),
                    patch=patch,
                )

            if not target.exists():
                return ImprovementResult(
                    success=False,
                    status="rejected",
                    error=(
                        f"Target file does not exist: "
                        f"{patch.path}"
                    ),
                    patch=patch,
                )

            baseline = self._snapshot(
                working_directory,
            )

            original = target.read_text(
                encoding="utf-8",
            )

            context = ExecutionContext(
                working_directory=working_directory,
            )

            patch_result = patch_engine.replace_line(
                context=context,
                path=patch.path,
                line=patch.line,
                content=patch.content,
            )

            if not patch_result.success:
                return ImprovementResult(
                    success=False,
                    status="rejected",
                    error=patch_result.error,
                    patch=patch,
                )

            tests = self._tests(
                working_directory,
                test_command,
            )

            output = tests.stdout

            if tests.stderr:
                output += (
                    "\n"
                    + tests.stderr
                )

            if tests.returncode == 0:

                return ImprovementResult(
                    success=True,
                    status="candidate_passed",
                    tests_output=output,
                    patch=patch,
                )

            if baseline is not None:

                restore = self._git(
                    working_directory,
                    f"reset --hard {baseline}",
                )

                if restore.returncode != 0:

                    return ImprovementResult(
                        success=False,
                        status="rollback_failed",
                        tests_output=output,
                        error=(
                            restore.stderr.strip()
                            or "Git rollback failed."
                        ),
                        patch=patch,
                    )

            else:

                try:

                    target.write_text(
                        original,
                        encoding="utf-8",
                    )

                except Exception as exc:

                    return ImprovementResult(
                        success=False,
                        status="rollback_failed",
                        tests_output=output,
                        error=str(exc),
                        patch=patch,
                    )

            return ImprovementResult(
                success=False,
                status="rejected",
                tests_output=output,
                error="Regression tests failed.",
                patch=patch,
            )

        except Exception as exc:

            return ImprovementResult(
                success=False,
                status="error",
                error=str(exc),
                patch=patch,
            )

    def repair(
        self,
        working_directory: str,
        provider,
        planner,
        prompt: str,
        source_code: str,
        diagnosis: dict,
        target_path: str,
        test_command: str,
        max_attempts: int = 3,
        experience_context: str = "",
    ) -> RepairResult:

        if max_attempts < 1:
            raise ValueError(
                "max_attempts must be at least 1."
            )

        current_source = source_code

        last_error = ""
        last_output = ""
        last_patch = None

        failed_patches: list[dict] = []

        if not experience_context:
            experience_context = (
                repair_experience_retriever.build_context(
                    diagnosis=diagnosis,
                    limit=3,
                )
            )

        for attempt in range(
            1,
            max_attempts + 1,
        ):

            repair_prompt = prompt

            if last_error or last_output:

                repair_prompt += (
                    "\n\nPrevious repair attempt failed."
                    "\nUse this test feedback to produce "
                    "a better patch."
                    f"\n\nPrevious error:\n{last_error}"
                    f"\n\nPrevious test output:\n{last_output}"
                )

            try:

                patch = self._plan(
                    planner=planner,
                    provider=provider,
                    prompt=repair_prompt,
                    source_code=current_source,
                    diagnosis=diagnosis,
                    target_path=target_path,
                    experience_context=experience_context,
                )

            except Exception as exc:

                experience_id = (
                    self._save_experience(
                        diagnosis=diagnosis,
                        target_path=target_path,
                        attempts=attempt,
                        failed_patches=failed_patches,
                        successful_patch=None,
                        test_output=last_output,
                    )
                )

                return RepairResult(
                    success=False,
                    status="planner_error",
                    attempts=attempt,
                    error=str(exc),
                    patch=last_patch,
                    failed_patches=failed_patches,
                    experience_id=experience_id,
                )

            last_patch = patch

            result = self.improve(
                working_directory=working_directory,
                patch=patch,
                test_command=test_command,
            )

            last_error = (
                result.error
                or ""
            )

            last_output = (
                result.tests_output
                or ""
            )

            if result.success:

                final_path = (
                    Path(working_directory)
                    / target_path
                )

                if final_path.exists():

                    current_source = (
                        final_path.read_text(
                            encoding="utf-8",
                        )
                    )

                experience_id = (
                    self._save_experience(
                        diagnosis=diagnosis,
                        target_path=target_path,
                        attempts=attempt,
                        failed_patches=failed_patches,
                        successful_patch=patch,
                        test_output=last_output,
                    )
                )

                return RepairResult(
                    success=True,
                    status="repaired",
                    attempts=attempt,
                    tests_output=last_output,
                    patch=patch,
                    failed_patches=failed_patches,
                    experience_id=experience_id,
                )

            if patch is not None:

                failed_patches.append(
                    asdict(patch)
                )

            if result.status == "rollback_failed":

                experience_id = (
                    self._save_experience(
                        diagnosis=diagnosis,
                        target_path=target_path,
                        attempts=attempt,
                        failed_patches=failed_patches,
                        successful_patch=None,
                        test_output=last_output,
                    )
                )

                return RepairResult(
                    success=False,
                    status="rollback_failed",
                    attempts=attempt,
                    tests_output=last_output,
                    error=last_error,
                    patch=patch,
                    failed_patches=failed_patches,
                    experience_id=experience_id,
                )

            current_path = (
                Path(working_directory)
                / target_path
            )

            if current_path.exists():

                current_source = (
                    current_path.read_text(
                        encoding="utf-8",
                    )
                )

        experience_id = (
            self._save_experience(
                diagnosis=diagnosis,
                target_path=target_path,
                attempts=max_attempts,
                failed_patches=failed_patches,
                successful_patch=None,
                test_output=last_output,
            )
        )

        return RepairResult(
            success=False,
            status="max_attempts",
            attempts=max_attempts,
            tests_output=last_output,
            error=(
                last_error
                or "Maximum repair attempts reached."
            ),
            patch=last_patch,
            failed_patches=failed_patches,
            experience_id=experience_id,
        )


self_improvement_engine = (
    SelfImprovementEngine()
)
