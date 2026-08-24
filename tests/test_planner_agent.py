from backend.app.agents.planner_agent import planner_agent


def test_planner_agent_handles_planning_requests():

    assert planner_agent.can_handle("Create a plan")
    assert planner_agent.can_handle("Build a roadmap")
    assert planner_agent.can_handle("Make a strategy")

    assert not planner_agent.can_handle(
        "What is Python?"
    )


def test_planner_agent_execute_contract():

    result = planner_agent.execute(
        "Create a plan for learning Python."
    )

    assert result["agent"] == "planner"
    assert result["status"] == "success"
    assert result["prompt"] == "Create a plan for learning Python."
