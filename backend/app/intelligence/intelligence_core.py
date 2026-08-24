from backend.app.agents.agent_manager import agent_manager

from backend.app.intelligence.execution_plan import ExecutionPlan
from backend.app.intelligence.intelligence_result import IntelligenceResult

from backend.app.intelligence.provider_selector import provider_selector
from backend.app.intelligence.tool_selector import tool_selector
from backend.app.intelligence.knowledge_selector import knowledge_selector
from backend.app.intelligence.rule_engine import rule_engine

from backend.app.intelligence.request_builder import request_builder


class IntelligenceCore:
    """
    Central intelligence module.

    Responsible only for planning.
    Does NOT execute anything.
    """

    def analyze(
        self,
        prompt: str,
        **kwargs,
    ) -> IntelligenceResult:

        agent = agent_manager.select(prompt)

        messages = [
            {
                "role": "user",
                "content": prompt,
            }
        ]

        request = request_builder.build(
            prompt=prompt,
            messages=messages,
            tools=[],
            metadata={},
        )

        plan = ExecutionPlan(
            prompt=prompt,
            request=request,
        )

        if agent:
            plan.agent = agent.name

        # -------------------------
        # Providers
        # -------------------------

        plan = provider_selector.select(plan)

        # -------------------------
        # Tools
        # -------------------------

        plan = tool_selector.select(plan)

        plan.request.tools = plan.tools

        # -------------------------
        # Knowledge
        # -------------------------

        plan = knowledge_selector.select(plan)
        plan = rule_engine.apply(plan)

        # -------------------------
        # Memory
        # -------------------------

        plan.use_memory = True

        # -------------------------
        # Workflow
        # -------------------------



        if plan.agent == "knowledge":
            plan.use_knowledge = True

        return IntelligenceResult(
            execution_plan=plan,
            confidence=1.0,
            reasoning=[
                "Execution plan created.",
                (
                    f"Selected agent: {plan.agent}"
                    if plan.agent
                    else "No agent selected."
                ),
                (
                    f"Selected providers: {', '.join(plan.providers)}"
                    if plan.providers
                    else "No providers selected."
                ),
                (
                    f"Selected tools: {', '.join(plan.tools)}"
                    if plan.tools
                    else "No tools selected."
                ),
                (
                    "Memory enabled."
                    if plan.use_memory
                    else "Memory disabled."
                ),
                (
                    "Knowledge enabled."
                    if plan.use_knowledge
                    else "Knowledge disabled."
                ),
                f"Workflow: {plan.workflow}",
            ],
            warnings=[],
        )

    def plan(
        self,
        prompt: str,
        **kwargs,
    ) -> IntelligenceResult:

        return self.analyze(
            prompt,
            **kwargs,
        )


# -------------------------------------------------
# Public API
# -------------------------------------------------

intelligence = IntelligenceCore()

# Backward compatibility

intelligence_core = intelligence
