import subprocess
import sys

from backend.app.core.kernel import kernel

from backend.app.intelligence.autonomous_task_producer import (
    autonomous_task_producer,
)

from backend.app.intelligence.autonomous_task_queue import (
    AutonomousTaskQueue,
)

from backend.app.intelligence.autonomous_supervisor import (
    autonomous_supervisor,
)

from backend.app.memory.experience_memory import (
    experience_memory,
)

from backend.app.providers.provider_manager import (
    provider_manager,
)


class CapturingProvider:

    def __init__(self, real_provider):
        self.real_provider = real_provider
        self.last_request = None

    def chat(self, request):
        self.last_request = request
        return self.real_provider.chat(request=request)


def test_real_lmstudio_receives_previous_repair_experience(
    tmp_path,
):

    kernel.start()

    if not provider_manager.exists("lmstudio"):
        return

    real_provider = provider_manager.get("lmstudio")

    # -------------------------------------------------
    # 1. Seed previous successful repair experience.
    # -------------------------------------------------

    experience_memory.save(
        error_type="ExperienceAssistedTypeError",
        error_message=(
            "unsupported operand type(s) "
            "for +: 'int' and 'str'"
        ),
        diagnosis={
            "error_type": "ExperienceAssistedTypeError",
            "line": 2,
            "message": (
                "unsupported operand type(s) "
                "for +: 'int' and 'str'"
            ),
        },
        target_path="broken.py",
        attempts=1,
        failed_patches=[],
        successful_patch={
            "path": "broken.py",
            "line": 2,
            "content": "result = value + 5",
        },
        test_output="15",
    )

    # -------------------------------------------------
    # 2. Create a NEW broken program.
    # -------------------------------------------------

    source = tmp_path / "broken.py"

    source.write_text(
        "value = 10\n"
        "result = value + '5'\n"
        "print(result)\n",
        encoding="utf-8",
    )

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

    diagnosis = {
        "error_type": "ExperienceAssistedTypeError",
        "line": 2,
        "message": (
            "unsupported operand type(s) "
            "for +: 'int' and 'str'"
        ),
    }

    # -------------------------------------------------
    # 3. Producer retrieves previous experience.
    # -------------------------------------------------

    task = autonomous_task_producer.create_repair_task(
        working_directory=str(tmp_path),
        source_code=source.read_text(
            encoding="utf-8",
        ),
        diagnosis=diagnosis,
        target_path="broken.py",
        prompt=(
            "Repair the Python program so that "
            "it executes successfully."
        ),
        test_command="python regression.py",
        max_attempts=3,
    )

    assert task.experience_context

    assert (
        "result = value + 5"
        in task.experience_context
    )

    # -------------------------------------------------
    # 4. Wrap the REAL LM Studio provider.
    #
    # The actual provider still performs the request.
    # We only capture the request sent to it.
    # -------------------------------------------------

    capturing_provider = CapturingProvider(
        real_provider,
    )

    import backend.app.intelligence.autonomous_runner as runner_module

    original_provider_manager = (
        runner_module.provider_manager
    )

    class CapturingProviderManager:

        @staticmethod
        def exists(name):
            return name == "lmstudio"

        @staticmethod
        def get(name):
            if name != "lmstudio":
                raise RuntimeError(
                    f"Unexpected provider: {name}"
                )

            return capturing_provider

    runner_module.provider_manager = (
        CapturingProviderManager()
    )

    try:

        queue = AutonomousTaskQueue()

        queue.add(task)

        result = autonomous_supervisor.run(
            queue=queue,
            provider_name="lmstudio",
            max_cycles=3,
            max_retries_per_task=1,
        )

    finally:

        runner_module.provider_manager = (
            original_provider_manager
        )

    # -------------------------------------------------
    # 5. Verify the REAL provider request.
    # -------------------------------------------------

    assert capturing_provider.last_request is not None

    request = capturing_provider.last_request

    request_text = (
        request.prompt
        + "\n"
        + "\n".join(
            str(message.get("content", ""))
            for message in request.messages
        )
    )

    assert (
        "PREVIOUS REPAIR EXPERIENCE:"
        in request_text
    )

    assert (
        "result = value + 5"
        in request_text
    )

    # -------------------------------------------------
    # 6. Verify autonomous repair.
    # -------------------------------------------------

    assert result.success is True
    assert result.status == "completed"
    assert result.tasks_completed >= 1

    final_source = source.read_text(
        encoding="utf-8",
    )

    assert "value + '5'" not in final_source

    # -------------------------------------------------
    # 7. Independent final verification.
    # -------------------------------------------------

    verification = subprocess.run(
        [sys.executable, "regression.py"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )

    assert verification.returncode == 0, (
        verification.stdout
        + "\n"
        + verification.stderr
    )

    assert verification.stdout.strip() == ""
