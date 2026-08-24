from backend.app.intelligence.execution_plan import ExecutionPlan
from backend.app.intelligence.tool_call import ToolCall
from backend.app.tools.tool_planner import tool_planner


class ToolCallPlanner:
    """
    Converts an ExecutionPlan into executable ToolCalls.
    """

    def build(
        self,
        plan: ExecutionPlan,
    ) -> list[ToolCall]:

        calls = []

        for tool in plan.tools:

            arguments = tool_planner.plan(
                tool=tool,
                prompt=plan.prompt,
            )

            calls.append(
                ToolCall(
                    tool=tool,
                    arguments=arguments,
                    required=True,
                    reason=f"ExecutionPlan selected '{tool}'.",
                )
            )

        return calls


tool_call_planner = ToolCallPlanner()