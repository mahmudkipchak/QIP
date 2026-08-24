from pathlib import Path

from backend.app.core.kernel import kernel
from backend.app.tools.execution_context import ExecutionContext
from backend.app.tools.coding_engine import coding_engine
from backend.app.tools.debugger import debugger
from backend.app.intelligence.patch_planner import patch_planner
from backend.app.intelligence.self_improvement_engine import (
    self_improvement_engine,
)
from backend.app.providers.provider_manager import provider_manager


def test_real_autonomous_code_repair(tmp_path):

    kernel.start()

    assert provider_manager.exists("lmstudio")

    provider = provider_manager.get("lmstudio")

    context = ExecutionContext(
        working_directory=str(tmp_path),
    )

    source = (
        "value = 10\n"
        "result = value + '5'\n"
        "print(result)\n"
    )

    write_result = coding_engine.write_file(
        context=context,
        path="broken.py",
        content=source,
    )

    assert write_result.success is True

    # -------------------------------------------------
    # Regression test
    # -------------------------------------------------

    regression = tmp_path / "regression.py"

    regression.write_text(
        """
import subprocess
import sys

result = subprocess.run(
    [sys.executable, "broken.py"],
    capture_output=True,
    text=True,
)

assert result.returncode == 0, result.stderr
assert result.stdout.strip() == "15", (
    f"Expected 15, got {result.stdout.strip()!r}"
)
""",
        encoding="utf-8",
    )

    # -------------------------------------------------
    # 1. REAL EXECUTION
    # -------------------------------------------------

    first_run = coding_engine.run(
        context=context,
        command="python broken.py",
    )

    assert first_run.success is False

    # -------------------------------------------------
    # 2. REAL DEBUGGER
    # -------------------------------------------------

    diagnosis = debugger.analyze(
        error=first_run.error or "",
    )

    assert diagnosis.error_type == "TypeError"
    assert diagnosis.line == 2

    # -------------------------------------------------
    # 3. READ CURRENT SOURCE
    # -------------------------------------------------

    file_path = Path(tmp_path) / "broken.py"

    current_source = file_path.read_text(
        encoding="utf-8",
    )

    # -------------------------------------------------
    # 4. REAL AUTONOMOUS REPAIR
    #
    # SelfImprovementEngine is now responsible for:
    # - experience retrieval
    # - LM Studio patch planning
    # - patch application
    # - regression testing
    # - retry
    # - rollback
    # - experience recording
    # -------------------------------------------------

    result = self_improvement_engine.repair(
        working_directory=str(tmp_path),
        provider=provider,
        planner=patch_planner,
        prompt=(
            "Repair the Python program so it executes "
            "successfully and produces the expected result."
        ),
        source_code=current_source,
        diagnosis={
            "error_type": diagnosis.error_type,
            "line": diagnosis.line,
            "message": diagnosis.message,
        },
        target_path="broken.py",
        test_command="python regression.py",
        max_attempts=3,
    )

    # -------------------------------------------------
    # 5. REPAIR MUST BE ACCEPTED ONLY AFTER REGRESSION
    # -------------------------------------------------

    assert result.success is True
    assert result.status == "repaired"
    assert 1 <= result.attempts <= 3

    assert result.patch is not None
    assert result.patch.path == "broken.py"
    assert result.patch.line >= 1
    assert result.patch.content

    # -------------------------------------------------
    # 6. VERIFY SOURCE
    # -------------------------------------------------

    final_source = file_path.read_text(
        encoding="utf-8",
    )

    assert "result = value + '5'" not in final_source

    # -------------------------------------------------
    # 7. VERIFY ACTUAL BEHAVIOR
    # -------------------------------------------------

    verification = coding_engine.run(
        context=context,
        command="python broken.py",
    )

    assert verification.success is True

    assert (
        verification.output or ""
    ).strip() == "15"

    # -------------------------------------------------
    # 8. VERIFY EXPERIENCE WAS RECORDED
    # -------------------------------------------------

    assert result.experience_id is not None
