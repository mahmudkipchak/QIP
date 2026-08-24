from backend.app.intelligence.execution_plan import ExecutionPlan
from backend.app.workflow.node_executor import NodeExecutor


def test_tool_node_does_not_execute_all_tools_again(monkeypatch):

    plan = ExecutionPlan(
        prompt="search for Python",
        tools=["search"],
    )

    context = type(
        "Context",
        (),
        {
            "plan": plan,
            "tool_results": None,
            "knowledge": None,
            "history": [],
            "messages": [],
            "metadata": {
                "prompt": plan.prompt,
            },
        },
    )()

    calls = {
        "single": 0,
    }

    def fake_execute_tool(tool_name, prompt):
        calls["single"] += 1
        return {
            "success": True,
            "output": "ok",
        }
    monkeypatch.setattr(
        "backend.app.workflow.node_executors.tool_executor.tool_service.execute_tool",
        fake_execute_tool,
    )
    node = type(
        "Node",
        (),
        {
            "type": "tool",
            "metadata": {"tool": "search"},
        },
    )()

    executor = NodeExecutor()

    executor.execute(
        node,
        context,
    )

    assert calls["single"] == 1
