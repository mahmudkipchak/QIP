class AgentPipeline:
    """
    Executes agent lifecycle.
    """

    def run(
        self,
        agent,
        context,
    ):

        context = agent.prepare(
            context,
        )

        context = agent.process(
            context,
        )

        context = agent.finalize(
            context,
        )

        return context


agent_pipeline = AgentPipeline()