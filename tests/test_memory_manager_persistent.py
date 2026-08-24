from backend.app.memory.memory_manager import memory_manager


def test_persistent_memory_crud():
    key = "__pytest_memory_manager__"

    memory_manager.delete(key)

    memory_manager.remember(key, "value1")
    assert memory_manager.recall(key) == "value1"

    memory_manager.remember(key, "value2")
    assert memory_manager.recall(key) == "value2"

    assert memory_manager.delete(key) is True
    assert memory_manager.recall(key) is None
