from typing import Any

from backend.app.agents.base_agent import BaseAgent


class PlannerAgent(BaseAgent):
    """
    Planning Agent.
    """

    @property
    def name(self) -> str:
        return "planner"

    @property
    def description(self) -> str:
        return "Creates plans and strategies."

    def can_handle(self, prompt: str) -> bool:
        text = prompt.lower()

        keywords = [
            "plan",
            "strategy",
            "roadmap",
            "schedule",
            "organize",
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
            "message": "PlannerAgent executed successfully.",
            "prompt": prompt,
        }


planner_agent = PlannerAgent()