from typing import Any

from backend.app.agents.base_agent import BaseAgent


class ResearchAgent(BaseAgent):
    """
    Research and information analysis agent.
    """

    @property
    def name(self) -> str:
        return "research"

    @property
    def description(self) -> str:
        return "Researches, analyzes and summarizes information."

    def can_handle(
        self,
        prompt: str,
    ) -> bool:

        text = prompt.lower()

        keywords = [
            "research",
            "analyze",
            "search",
            "information",
            "study",
            "investigate",
        ]

        return any(
            word in text
            for word in keywords
        )

    def execute(
        self,
        prompt: str,
        **kwargs: Any,
    ) -> Any:

        return {
            "agent": self.name,
            "status": "success",
            "message": "ResearchAgent executed successfully.",
            "prompt": prompt,
        }


research_agent = ResearchAgent()
