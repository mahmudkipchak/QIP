from typing import Any

from backend.app.agents.base_agent import BaseAgent


class MemoryAgent(BaseAgent):
    """
    Memory Agent.
    """

    @property
    def name(self) -> str:
        return "memory"

    @property
    def description(self) -> str:
        return "Works with long-term memory."

    def can_handle(self, prompt: str) -> bool:
        text = prompt.lower()

        keywords = [
            "remember",
            "memory",
            "recall",
            "forget",
        ]

        return any(word in text for word in keywords)

    def execute(
        self,
        prompt: str,
        **kwargs: Any,
    ) -> Any:
        return {
            "agent": self.name,
            "status": "success",
            "message": "MemoryAgent executed successfully.",
            "prompt": prompt,
        }


memory_agent = MemoryAgent()