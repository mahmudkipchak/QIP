import pytest

from backend.app.intelligence.autonomous_task import (
    AutonomousTask,
)

from backend.app.intelligence.autonomous_task_validator import (
    autonomous_task_validator,
)


def make_task(
    target_path="broken.py",
):

    return AutonomousTask(
        working_directory=".",
        source_code="print('test')",
        diagnosis={},
        target_path=target_path,
        prompt="Repair the program.",
        test_command="python broken.py",
        max_attempts=3,
    )


def test_validator_accepts_valid_task():

    task = make_task()

    assert autonomous_task_validator.is_valid(
        task
    )


def test_validator_rejects_path_escape():

    task = make_task(
        target_path="../outside.py",
    )

    assert not autonomous_task_validator.is_valid(
        task
    )


def test_validator_rejects_invalid_attempts():

    task = make_task()
    task.max_attempts = 0

    with pytest.raises(ValueError):
        autonomous_task_validator.validate(
            task
        )


def test_validator_rejects_non_task():

    with pytest.raises(TypeError):
        autonomous_task_validator.validate(
            "not a task"
        )
