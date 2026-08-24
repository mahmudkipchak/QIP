import pytest

from backend.app.intelligence.autonomous_task import (
    AutonomousTask,
)
from backend.app.intelligence.autonomous_task_queue import (
    AutonomousTaskQueue,
)


def make_task(
    name: str,
) -> AutonomousTask:

    return AutonomousTask(
        working_directory=".",
        source_code="print('test')",
        diagnosis={},
        target_path=f"{name}.py",
        prompt=f"Repair {name}.",
        test_command=f"python {name}.py",
    )


def test_queue_adds_and_returns_tasks_in_fifo_order():

    queue = AutonomousTaskQueue()

    first = make_task("first")
    second = make_task("second")
    third = make_task("third")

    queue.add(first)
    queue.add(second)
    queue.add(third)

    assert queue.size == 3
    assert queue.empty is False

    assert queue.get_next() is first
    assert queue.get_next() is second
    assert queue.get_next() is third

    assert queue.get_next() is None
    assert queue.empty is True


def test_queue_peek_does_not_remove_task():

    queue = AutonomousTaskQueue()

    task = make_task("first")

    queue.add(task)

    assert queue.peek() is task
    assert queue.size == 1

    assert queue.get_next() is task
    assert queue.size == 0


def test_queue_rejects_invalid_objects():

    queue = AutonomousTaskQueue()

    with pytest.raises(TypeError):
        queue.add("not a task")

    assert queue.empty is True


def test_queue_clear_removes_all_tasks():

    queue = AutonomousTaskQueue()

    queue.add(make_task("first"))
    queue.add(make_task("second"))

    assert queue.size == 2

    queue.clear()

    assert queue.size == 0
    assert queue.empty is True
    assert queue.get_next() is None
