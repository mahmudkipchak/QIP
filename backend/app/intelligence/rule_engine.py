from backend.app.intelligence.execution_plan import ExecutionPlan


class RuleEngine:
    """
    Applies intelligence rules to execution plans.
    """

    def apply(
        self,
        plan: ExecutionPlan,
    ) -> ExecutionPlan:

        prompt = plan.prompt.lower()

        # Memory

        memory_words = [
            "remember",
            "memory",
            "recall",
            "previous",
            "history",
        ]

        if any(word in prompt for word in memory_words):
            plan.use_memory = True

        # Knowledge

        knowledge_words = [
            "pdf",
            "document",
            "manual",
            "knowledge",
            "rag",
            "book",
            "article",
        ]

        if any(word in prompt for word in knowledge_words):
            plan.use_knowledge = True

        # Workflow

        workflow_words = [
            "and",
            "then",
            "after",
            "compare",
            "analyze",
            "summarize",
        ]

        if any(word in prompt for word in workflow_words):
            plan.workflow = "multi"

        return plan


rule_engine = RuleEngine()