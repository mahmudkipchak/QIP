from backend.app.agents.agent_pipeline import agent_pipeline
from backend.app.agents.coding_agent import coding_agent
from backend.app.orchestrator.execution_context import ExecutionContext


def test_agent_pipeline_runs_full_lifecycle():

    context = ExecutionContext(
        plan=None,
    )

    result = agent_pipeline.run(
        coding_agent,
        context,
    )

    assert result is context

    assert context.metadata["agent"] == "coding"
    assert context.metadata["coding"] is True
    assert context.metadata["coding_finished"] is True
