from backend.app.agents.base_agent import BaseAgent


class AgentManager:
    """
    Registers and manages QIP agents.
    """

    def __init__(self):
        self._agents: dict[str, BaseAgent] = {}

    def register(self, agent: BaseAgent):
        self._agents[agent.name] = agent

    def get(self, name: str) -> BaseAgent:
        if name not in self._agents:
            raise ValueError(f"Agent '{name}' is not registered.")
        return self._agents[name]

    def list(self) -> list[str]:
        return sorted(self._agents.keys())

    def exists(self, name: str) -> bool:
        return name in self._agents

    def unregister(self, name: str):
        self._agents.pop(name, None)

    def clear(self):
        self._agents.clear()

    def select(self, prompt: str):
        """
        Finds the first agent that can handle the prompt.
        """
        for agent in self._agents.values():
            if agent.can_handle(prompt):
                return agent

        return None

    def handle(self, prompt: str):
        """
        Selects an agent and executes it.
        """
        agent = self.select(prompt)

        if agent is None:
            raise ValueError("No suitable agent found.")

        return agent.handle(prompt)


agent_manager = AgentManager()