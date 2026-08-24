from typing import Any

from backend.app.agents.base_agent import BaseAgent


class CodingAgent(BaseAgent):

    @property
    def name(self) -> str:
        return "coding"

    @property
    def description(self) -> str:
        return "Writes, reviews and debugs code."

    def can_handle(
        self,
        prompt: str,
    ) -> bool:

        text = prompt.lower()

        keywords = [
            "python",
            "code",
            "bug",
            "debug",
            "java",
            "function",
            "class",
            "algorithm",
            "program",
        ]

        return any(
            word in text
            for word in keywords
        )

    # -------------------------
    # Pipeline
    # -------------------------

    def prepare(
        self,
        context,
    ):

        context.metadata["agent"] = self.name

        return context

    def process(
        self,
        context,
    ):

        context.metadata["coding"] = True

        return context

    def finalize(
        self,
        context,
    ):

        context.metadata["coding_finished"] = True

        return context

    # -------------------------

    def execute(
        self,
        prompt: str,
        **kwargs: Any,
    ) -> Any:

        return {
            "agent": self.name,
            "status": "success",
        }


coding_agent = CodingAgent()