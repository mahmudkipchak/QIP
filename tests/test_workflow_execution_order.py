from backend.app.workflow.workflow import Workflow
from backend.app.workflow.workflow_node import WorkflowNode
from backend.app.workflow.workflow_runtime import WorkflowRuntime


def test_workflow_runtime_respects_dependencies():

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

    assert [node.id for node in runtime.ready()] == ["knowledge"]

    runtime.start("knowledge")
    runtime.finish("knowledge")

    assert [node.id for node in runtime.ready()] == ["memory"]

    runtime.start("memory")
    runtime.finish("memory")

    assert [node.id for node in runtime.ready()] == ["agent"]

    runtime.start("agent")
    runtime.finish("agent")

    assert [node.id for node in runtime.ready()] == ["provider"]
