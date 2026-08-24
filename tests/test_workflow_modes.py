from backend.app.intelligence.execution_plan import ExecutionPlan
from backend.app.workflow.workflow_builder import workflow_builder


def test_multi_workflow_builds_sequential_dependency_chain():

    plan = ExecutionPlan(
        prompt="remember the previous PDF document and compare it",
        providers=["openai", "ollama"],
        tools=[],
        workflow="multi",
        use_memory=True,
        use_knowledge=True,
        agent="knowledge",
    )

    workflow = workflow_builder.build(plan)

    nodes = {
        node.id: node
        for node in workflow.nodes
    }

    assert "knowledge" in nodes
    assert "memory" in nodes
    assert "agent" in nodes
    assert "provider" in nodes

    assert nodes["memory"].depends_on == ["knowledge"]
    assert nodes["agent"].depends_on == ["memory"]
    assert nodes["provider"].depends_on == ["agent"]
