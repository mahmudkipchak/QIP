from backend.app.workflow.workflow import Workflow
from backend.app.workflow.workflow_node import WorkflowNode


class WorkflowBuilder:
    """
    Builds a workflow graph from an ExecutionPlan.
    """

    def build(
        self,
        plan,
    ) -> Workflow:

        workflow = Workflow()

        previous = None

        # -------------------------
        # Knowledge
        # -------------------------

        if plan.use_knowledge:

            node = WorkflowNode(
                id="knowledge",
                type="knowledge",
                depends_on=[],
            )

            workflow.add_node(node)

            previous = node.id

        # -------------------------
        # Memory
        # -------------------------

        if plan.use_memory:

            node = WorkflowNode(
                id="memory",
                type="memory",
                depends_on=[previous] if previous else [],
            )

            workflow.add_node(node)

            previous = node.id

        # -------------------------
        # Agent
        # -------------------------

        if plan.agent:

            node = WorkflowNode(
                id="agent",
                type="agent",
                agent=plan.agent,
                depends_on=[previous] if previous else [],
            )

            workflow.add_node(node)

            previous = node.id

        # -------------------------
        # Tools
        # -------------------------

        for tool in plan.tools:

            node = WorkflowNode(
                id=f"tool:{tool}",
                type="tool",
                metadata={
                    "tool": tool,
                },
                depends_on=[previous] if previous else [],
            )

            workflow.add_node(node)

            previous = node.id

        # -------------------------
        # Provider
        # -------------------------

        provider = plan.providers[0] if plan.providers else None

        node = WorkflowNode(
            id="provider",
            type="provider",
            provider=provider,
            depends_on=[previous] if previous else [],
        )

        workflow.add_node(node)

        return workflow


workflow_builder = WorkflowBuilder()