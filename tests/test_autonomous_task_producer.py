from backend.app.intelligence.autonomous_task import (
    AutonomousTask,
)

from backend.app.intelligence.autonomous_task_producer import (
    autonomous_task_producer,
)

from backend.app.intelligence.autonomous_task_queue import (
    AutonomousTaskQueue,
)


def test_producer_creates_repair_task():

    task = autonomous_task_producer.create_repair_task(
        working_directory=".",
        source_code="print('test')",
        diagnosis={
            "error_type": "TypeError",
            "line": 2,
        },
        target_path="broken.py",
        prompt="Repair the TypeError.",
        test_command="python broken.py",
    )

    assert isinstance(
        task,
        AutonomousTask,
    )

    assert task.target_path == "broken.py"
    assert task.max_attempts == 3


def test_producer_creates_verification_task():

    task = (
        autonomous_task_producer
        .create_verification_task(
            working_directory=".",
            source_code="print('15')",
            target_path="broken.py",
            test_command="python broken.py",
        )
    )

    assert isinstance(
        task,
        AutonomousTask,
    )

    assert task.max_attempts == 1
    assert "Verify" in task.prompt


def test_producer_enqueues_valid_task():

    queue = AutonomousTaskQueue()

    task = autonomous_task_producer.create_repair_task(
        working_directory=".",
        source_code="print('test')",
        diagnosis={},
        target_path="broken.py",
        prompt="Repair.",
        test_command="python broken.py",
    )

    autonomous_task_producer.enqueue(
        queue,
        task,
    )

    assert queue.size == 1
    assert queue.peek() is task
