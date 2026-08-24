from backend.app.intelligence.autonomous_runner import (
    AutonomousRunner,
)
from backend.app.intelligence.autonomous_task import (
    AutonomousTask,
)


def test_autonomous_runner_rejects_path_escape(
    tmp_path,
):

    source = tmp_path / "broken.py"

    source.write_text(
        "print('test')\n",
        encoding="utf-8",
    )

    task = AutonomousTask(
        working_directory=str(tmp_path),
        source_code=source.read_text(
            encoding="utf-8"
        ),
        diagnosis={},
        target_path="../outside.py",
        prompt="Repair the program.",
        test_command="python broken.py",
    )

    result = AutonomousRunner().run(
        task,
    )

    assert result.success is False
    assert result.status == "rejected_path"


def test_autonomous_runner_rejects_missing_target(
    tmp_path,
):

    task = AutonomousTask(
        working_directory=str(tmp_path),
        source_code="",
        diagnosis={},
        target_path="missing.py",
        prompt="Repair the program.",
        test_command="python missing.py",
    )

    result = AutonomousRunner().run(
        task,
    )

    assert result.success is False
    assert result.status == "target_not_found"
    
def test_autonomous_runner_restricts_low_confidence(
    tmp_path,
    monkeypatch,
):

    source = tmp_path / "broken.py"

    source.write_text(
        "print('test')\n",
        encoding="utf-8",
    )

    task = AutonomousTask(
        working_directory=str(tmp_path),
        source_code=source.read_text(
            encoding="utf-8"
        ),
        diagnosis={},
        target_path="broken.py",
        prompt="Repair the program.",
        test_command="python broken.py",
    )

    class FakeSelfModel:

        def build(self):
            return {
                "confidence": 0.30,
                "confidence_signal": "LOW",
                "decision_policy": "restricted",
            }

    monkeypatch.setattr(
        "backend.app.intelligence.autonomous_runner.self_model",
        FakeSelfModel(),
        raising=False,
    )

    runner = AutonomousRunner()

    result = runner.run(task)

    assert result.success is False
    assert result.status == "restricted"
    assert runner.tasks_used == 0
