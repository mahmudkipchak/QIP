from backend.app.agents.research_agent import research_agent


def test_research_agent_handles_research_requests():

    assert research_agent.can_handle(
        "Research this topic"
    )

    assert research_agent.can_handle(
        "Analyze this information"
    )

    assert research_agent.can_handle(
        "Search for information"
    )

    assert not research_agent.can_handle(
        "What is 2+2?"
    )


def test_research_agent_execute_contract():

    result = research_agent.execute(
        "Research QIP",
    )

    assert result["agent"] == "research"
    assert result["status"] == "success"
    assert result["prompt"] == "Research QIP"
