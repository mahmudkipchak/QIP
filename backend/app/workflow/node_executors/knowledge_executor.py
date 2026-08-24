from backend.app.knowledge.knowledge_service import knowledge_service

from backend.app.workflow.node_executors.base_executor import (
    BaseNodeExecutor,
)


class KnowledgeExecutor(BaseNodeExecutor):
    """
    Loads RAG context into ExecutionContext.
    """

    @property
    def node_type(self) -> str:
        return "knowledge"

    def execute(
        self,
        node,
        context,
    ):

        context.knowledge = knowledge_service.get_context(
            context.plan.prompt,
        )

        print("\n========== KNOWLEDGE ==========\n")
        print(repr(context.knowledge))
        print("\n===============================\n")

        return context


knowledge_executor = KnowledgeExecutor()