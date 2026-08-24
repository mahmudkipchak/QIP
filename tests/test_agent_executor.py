from backend.app.workflow.node_executors.agent_executor import AgentExecutor
from backend.app.workflow.workflow_node import WorkflowNode
from backend.app.orchestrator.execution_context import ExecutionContext


class FakeAgent:

    name = "fake"

    def prepare(self, context):
        context.metadata["prepared"] = True
        return context

    def process(self, context):
        context.metadata["processed"] = True
        return context

    def execute(self, prompt, **kwargs):
        return {
            "agent": self.name,
            "status": "success",
            "response": "fake result",
        }

    def finalize(self, context):
        context.metadata["finalized"] = True
        return context


def test_agent_executor_runs_agent_execute(monkeypatch):

    fake_agent = FakeAgent()

    monkeypatch.setattr(
        "backend.app.workflow.node_executors.agent_executor.agent_manager.exists",
        lambda name: True,
    )

    monkeypatch.setattr(
        "backend.app.workflow.node_executors.agent_executor.agent_manager.get",
        lambda name: fake_agent,
    )

    context = ExecutionContext(
        plan=None,
    )

    context.metadata["prompt"] = "test prompt"

    node = WorkflowNode(
        id="agent",
        type="agent",
        agent="fake",
    )

    result = AgentExecutor().execute(
        node,
        context,
    )

    assert result is context
    assert context.metadata["prepared"] is True
    assert context.metadata["processed"] is True
    assert context.metadata["finalized"] is True
    assert context.metadata["agent_result"]["response"] == "fake result"
