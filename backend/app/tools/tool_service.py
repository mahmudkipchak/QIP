from backend.app.intelligence.execution_plan import ExecutionPlan
from backend.app.intelligence.tool_call_planner import tool_call_planner

from backend.app.tools.execution_context import ExecutionContext
from backend.app.tools.tool_executor import tool_executor


class ToolService:
    """
    Executes ToolCalls produced by Intelligence.
    """

    def execute(
        self,
        plan: ExecutionPlan,
    ) -> dict:

        context = ExecutionContext()

        results = {}

        calls = tool_call_planner.build(plan)

        for call in calls:

            result = tool_executor.execute(
                tool_name=call.tool,
                context=context,
                **call.arguments,
            )

            results[call.tool] = {
                "success": result.success,
                "output": result.output,
                "error": result.error,
                "metadata": result.metadata,
            }

        return results

    def execute_tool(
        self,
        tool_name: str,
        prompt: str,
    ) -> dict:
        """
        Executes a single tool.
        """

        plan = ExecutionPlan(
            prompt=prompt,
        )

        plan.tools = [tool_name]

        results = self.execute(
            plan,
        )

        return results.get(tool_name)


tool_service = ToolService()