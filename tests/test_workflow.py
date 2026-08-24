from backend.app.core.kernel import kernel
from backend.app.intelligence.intelligence_core import intelligence
from backend.app.workflow.workflow_builder import workflow_builder


def test_simple_workflow():

    kernel.start()

    result = intelligence.plan(
        "Hello"
    )

    workflow = workflow_builder.build(
        result.execution_plan,
    )

    assert workflow is not None
    assert len(workflow.nodes) >= 1


def test_memory_workflow():

    kernel.start()

    result = intelligence.plan(
        "My name is Mahmud."
    )

    workflow = workflow_builder.build(
        result.execution_plan,
    )

    node_types = [
        node.type
        for node in workflow.nodes
    ]

    assert "memory" in node_types


def test_knowledge_workflow():

    kernel.start()

    result = intelligence.plan(
        "What is QIP?"
    )

    workflow = workflow_builder.build(
        result.execution_plan,
    )

    node_types = [
        node.type
        for node in workflow.nodes
    ]

    assert "knowledge" in node_types


def test_tool_workflow():

    kernel.start()

    result = intelligence.plan(
        "python print(2+2)"
    )

    workflow = workflow_builder.build(
        result.execution_plan,
    )

    node_types = [
        node.type
        for node in workflow.nodes
    ]

    assert "tool" in node_types


def test_provider_node():

    kernel.start()

    result = intelligence.plan(
        "Hello"
    )

    workflow = workflow_builder.build(
        result.execution_plan,
    )

    providers = [
        node.provider
        for node in workflow.nodes
        if node.type == "provider"
    ]

    assert len(providers) == 1

    assert (
        providers[0]
        == result.execution_plan.providers[0]
    )
from backend.app.intelligence.execution_plan import ExecutionPlan
from backend.app.workflow.workflow_builder import workflow_builder
