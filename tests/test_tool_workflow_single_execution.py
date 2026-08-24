from backend.app.intelligence.execution_plan import ExecutionPlan
from backend.app.workflow.workflow_builder import workflow_builder
from backend.app.workflow.workflow_runtime import WorkflowRuntime
from backend.app.workflow.workflow_executor import WorkflowExecutor


def test_tool_workflow_executes_tool_node_once(monkeypatch):

    plan = ExecutionPlan(
        prompt="search for Python",
        providers=["openai"],
        tools=["search"],
        workflow="multi",
    )

    workflow = workflow_builder.build(plan)
    runtime = WorkflowRuntime(workflow)

    calls = []

    class FakeNodeExecutor:

        def execute(self, node, context):
            if node.type == "tool":
                calls.append(node.metadata["tool"])
            return context

    monkeypatch.setattr(
        "backend.app.workflow.workflow_executor.node_executor",
        FakeNodeExecutor(),
    )

    WorkflowExecutor().execute(
        runtime,
        type("Context", (), {})(),
    )

    assert calls == ["search"]
