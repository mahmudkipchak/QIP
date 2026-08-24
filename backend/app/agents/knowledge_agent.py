from typing import Any

from backend.app.agents.base_agent import BaseAgent


class KnowledgeAgent(BaseAgent):
    """
    Knowledge Base Agent.
    """

    @property
    def name(self) -> str:
        return "knowledge"

    @property
    def description(self) -> str:
        return "Works with documents and the knowledge base."

    def can_handle(
        self,
        prompt: str,
    ) -> bool:

        text = prompt.lower()

        keywords = [
            "qip",
            "pdf",
            "document",
            "knowledge",
            "library",
            "rag",
            "file",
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
            "message": "KnowledgeAgent executed successfully.",
            "prompt": prompt,
        }


knowledge_agent = KnowledgeAgent()