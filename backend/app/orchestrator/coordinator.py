from typing import Any

from backend.app.intelligence.intelligence_core import intelligence_core
from backend.app.orchestrator.executor import executor
from backend.app.orchestrator.execution_report import (
    ExecutionReport,
)
from backend.app.orchestrator.task import Task


class Coordinator:
    """
    Central execution coordinator.
    """

    def execute(
        self,
        prompt: str,
        **kwargs: Any,
    ) -> ExecutionReport:

        intelligence = intelligence_core.analyze(
            prompt,
            **kwargs,
        )

        plan = intelligence.execution_plan

        task = Task(
            plan=plan,
        )

        if plan.providers:
            task.provider = plan.providers[0]

        report = executor.execute(
            task,
        )

        report.agent = plan.agent

        report.execution_plan = plan

        report.reasoning = intelligence.reasoning

        report.warnings = intelligence.warnings

        report.confidence = max(
            report.confidence,
            intelligence.confidence,
        )

        return report


coordinator = Coordinator()