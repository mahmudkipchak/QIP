from backend.app.tools.tool_service import tool_service

from backend.app.workflow.node_executors.base_executor import (
    BaseNodeExecutor,
)


class ToolExecutor(BaseNodeExecutor):
    """
    Executes a single workflow tool node.
    """

    @property
    def node_type(self) -> str:
        return "tool"

    def execute(
        self,
        node,
        context,
    ):

        tool_name = node.metadata["tool"]

        result = tool_service.execute_tool(
            tool_name=tool_name,
            prompt=context.plan.prompt,
        )

        if context.tool_results is None:
            context.tool_results = {}

        context.tool_results[tool_name] = result

        return context


tool_executor = ToolExecutor()