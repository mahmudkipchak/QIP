from backend.app.agents.knowledge_agent import knowledge_agent


def test_knowledge_agent_handles_knowledge_requests():

    assert knowledge_agent.can_handle("What is QIP?")
    assert knowledge_agent.can_handle("Search this PDF")
    assert knowledge_agent.can_handle("Find this document")

    assert not knowledge_agent.can_handle(
        "What is 2+2?"
    )


def test_knowledge_agent_execute_contract():

    result = knowledge_agent.execute(
        "What is QIP?"
    )

    assert result["agent"] == "knowledge"
    assert result["status"] == "success"
    assert result["prompt"] == "What is QIP?"
