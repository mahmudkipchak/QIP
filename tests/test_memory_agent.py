from backend.app.agents.memory_agent import memory_agent


def test_memory_agent_handles_memory_requests():

    assert memory_agent.can_handle("Remember my name")
    assert memory_agent.can_handle("Show my memory")
    assert memory_agent.can_handle("Recall our conversation")

    assert not memory_agent.can_handle(
        "What is Python?"
    )


def test_memory_agent_execute_contract():

    result = memory_agent.execute(
        "Remember my name is Mahmud."
    )

    assert result["agent"] == "memory"
    assert result["status"] == "success"
    assert result["prompt"] == "Remember my name is Mahmud."
