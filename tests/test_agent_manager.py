from backend.app.core.kernel import kernel
from backend.app.agents.agent_manager import agent_manager


def test_agent_registration():
    kernel.start()

    agents = agent_manager.list()

    assert "coding" in agents
    assert "knowledge" in agents
    assert "memory" in agents
    assert "planner" in agents
    assert "research" in agents


def test_agent_exists():
    kernel.start()

    assert agent_manager.exists("coding")
    assert agent_manager.exists("knowledge")
    assert agent_manager.exists("memory")
    assert agent_manager.exists("planner")
    assert agent_manager.exists("research")


def test_agent_get():
    kernel.start()

    agent = agent_manager.get("coding")

    assert agent is not None
    assert agent.name == "coding"


def test_agent_selection():
    kernel.start()

    agent = agent_manager.select("python print(10+5)")

    assert agent is not None
    assert agent.name == "coding"