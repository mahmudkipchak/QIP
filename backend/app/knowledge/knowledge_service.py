from backend.app.knowledge.context_builder import context_builder


class KnowledgeService:
    """
    Provides knowledge context for execution.
    """

    def get_context(
        self,
        query: str,
    ) -> str:

        return context_builder.build(query)


knowledge_service = KnowledgeService()