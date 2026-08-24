from backend.app.intelligence.execution_plan import ExecutionPlan
from backend.app.orchestrator.execution_context import ExecutionContext
from backend.app.prompt.prompt_builder import prompt_builder


def create_context():

    context = ExecutionContext(
        plan=ExecutionPlan(
            prompt="Hello",
            providers=["ollama"],
        )
    )

    context.history = [
        {
            "role": "user",
            "content": "Previous message",
        }
    ]

    context.knowledge = (
        "[1]\nQIP is an AI orchestration platform."
    )

    context.tool_results = {
        "calculator": {
            "success": True,
            "output": 4,
        }
    }

    return context


def test_prompt_contains_system():

    context = create_context()

    messages = prompt_builder.build(context)

    assert messages[0]["role"] == "system"


def test_prompt_contains_knowledge():

    context = create_context()

    messages = prompt_builder.build(context)

    assert any(
        message["role"] == "system"
        and "Relevant knowledge" in message["content"]
        for message in messages
    )


def test_prompt_contains_tool_results():

    context = create_context()

    messages = prompt_builder.build(context)

    assert any(
        message["role"] == "system"
        and "Tool Results" in message["content"]
        for message in messages
    )


def test_prompt_contains_history():

    context = create_context()

    messages = prompt_builder.build(context)

    assert any(
        message["role"] == "user"
        and message["content"] == "Previous message"
        for message in messages
    )


def test_prompt_contains_user_prompt():

    context = create_context()

    messages = prompt_builder.build(context)

    assert messages[-1]["role"] == "user"
    assert messages[-1]["content"] == "Hello"