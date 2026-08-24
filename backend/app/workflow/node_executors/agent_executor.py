from backend.app.agents.agent_manager import agent_manager
from backend.app.workflow.node_executors.base_executor import BaseNodeExecutor


class AgentExecutor(BaseNodeExecutor):
    """
    Executes agent workflow nodes.
    """

    @property
    def node_type(self) -> str:
        return "agent"

    def execute(
        self,
        node,
        context,
    ):

        if not agent_manager.exists(node.agent):
            return context

        agent = agent_manager.get(
            node.agent,
        )

        context = agent.prepare(
            context,
        )

        context = agent.process(
            context,
        )

        prompt = context.metadata.get(
            "prompt",
            "",
        )

        result = agent.execute(
            prompt,
        )

        context.metadata["agent_result"] = result

        context = agent.finalize(
            context,
        )

        return context


agent_executor = AgentExecutor()
