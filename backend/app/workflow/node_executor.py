from backend.app.workflow.node_executors.registry import (
    node_executor_registry,
)

from backend.app.prompt.prompt_builder import prompt_builder



class NodeExecutor:
    """
    Executes workflow nodes.
    """

    def execute(
        self,
        node,
        context,
    ):

        context = self.execute_node(
            node,
            context,
        )

        self.build_prompt(
            context,
        )

        return context

    def execute_node(
        self,
        node,
        context,
    ):

        if node_executor_registry.exists(
            node.type,
        ):

            executor = node_executor_registry.get(
                node.type,
            )

            context = executor.execute(
                node,
                context,
            )

        return context

    def execute_tools(
        self,
        context,
    ):

        if context.plan.tools:

            context.tool_results = tool_service.execute(
                context.plan,
            )

        return context

    def build_prompt(
        self,
        context,
    ):

        prompt_builder.build(
            context,
        )

        return context


node_executor = NodeExecutor()

