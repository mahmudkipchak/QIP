from backend.app.intelligence.execution_plan import ExecutionPlan


class KnowledgeSelector:
    """
    Decides whether the knowledge pipeline should be enabled.

    Knowledge is enabled only when the selected agent
    explicitly requires it.
    """

    def select(
        self,
        plan: ExecutionPlan,
    ) -> ExecutionPlan:

        if plan.agent == "knowledge":
            plan.use_knowledge = True

        return plan


knowledge_selector = KnowledgeSelector()
