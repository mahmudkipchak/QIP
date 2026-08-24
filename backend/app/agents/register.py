from backend.app.agents.agent_manager import agent_manager

from backend.app.agents.research_agent import research_agent
from backend.app.agents.coding_agent import coding_agent
from backend.app.agents.knowledge_agent import knowledge_agent
from backend.app.agents.memory_agent import memory_agent
from backend.app.agents.planner_agent import planner_agent


def register_agents():
    """
    Register all available agents.
    """

    agent_manager.clear()

    agent_manager.register(research_agent)
    agent_manager.register(coding_agent)
    agent_manager.register(knowledge_agent)
    agent_manager.register(memory_agent)
    agent_manager.register(planner_agent)