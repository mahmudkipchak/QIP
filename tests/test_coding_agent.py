from backend.app.agents.coding_agent import coding_agent


def test_coding_agent_handles_code_requests():

    assert coding_agent.can_handle("Write Python code")
    assert coding_agent.can_handle("Debug this function")
    assert not coding_agent.can_handle("What is the weather?")


def test_coding_agent_execute_contract():

    result = coding_agent.execute(
        "Write Python code",
    )

    assert result["agent"] == "coding"
    assert result["status"] == "success"
