from backend.app.workflow.workflow import Workflow
from backend.app.workflow.workflow_node import WorkflowNode
from backend.app.workflow.workflow_runtime import WorkflowRuntime
from backend.app.workflow.workflow_executor import WorkflowExecutor


def test_workflow_executor_runs_nodes_in_dependency_order(monkeypatch):

    workflow = Workflow()

    workflow.add_node(
        WorkflowNode(
            id="knowledge",
            type="knowledge",
        )
    )

    workflow.add_node(
        WorkflowNode(
            id="memory",
            type="memory",
            depends_on=["knowledge"],
        )
    )

    workflow.add_node(
        WorkflowNode(
            id="agent",
            type="agent",
            depends_on=["memory"],
        )
    )

    workflow.add_node(
        WorkflowNode(
            id="provider",
            type="provider",
            depends_on=["agent"],
        )
    )

    runtime = WorkflowRuntime(workflow)

    executed = []

    class FakeNodeExecutor:

        def execute(self, node, context):
            executed.append(node.id)
            return context

    executor = WorkflowExecutor()

    monkeypatch.setattr(
        "backend.app.workflow.workflow_executor.node_executor",
        FakeNodeExecutor(),
    )

    context = object()

    executor.execute(
        runtime,
        context,
    )

    assert executed == [
        "knowledge",
        "memory",
        "agent",
        "provider",
    ]
