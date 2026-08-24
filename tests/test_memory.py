from backend.app.memory.memory_manager import memory_manager


def test_remember_and_recall():

    memory_manager.remember(
        "pytest_key",
        "pytest_value",
    )

    value = memory_manager.recall(
        "pytest_key",
    )

    assert value == "pytest_value"


def test_update_memory():

    memory_manager.remember(
        "pytest_key",
        "value1",
    )

    memory_manager.remember(
        "pytest_key",
        "value2",
    )

    value = memory_manager.recall(
        "pytest_key",
    )

    assert value == "value2"


def test_unknown_key():

    value = memory_manager.recall(
        "this_key_should_not_exist",
    )

    assert value is None


def test_conversation_memory():

    conversation_id = "pytest_conversation"

    memory_manager.add_message(
        conversation_id,
        {
            "role": "user",
            "content": "Hello",
        },
    )

    memory_manager.add_message(
        conversation_id,
        {
            "role": "assistant",
            "content": "Hi!",
        },
    )

    history = memory_manager.get_messages(
        conversation_id,
    )

    assert len(history) >= 2

    assert history[-2]["role"] == "user"
    assert history[-2]["content"] == "Hello"

    assert history[-1]["role"] == "assistant"
    assert history[-1]["content"] == "Hi!"
