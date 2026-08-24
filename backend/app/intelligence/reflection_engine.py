from dataclasses import dataclass, field
from typing import Any

from backend.app.providers.consensus_result import ConsensusResult
from backend.app.orchestrator.execution_report import ExecutionReport


@dataclass(slots=True)
class Reflection:
    category: str
    title: str
    content: str
    confidence: float
    importance: float
    evidence: list[str] = field(default_factory=list)


@dataclass(slots=True)
class ReflectionResult:
    success: bool
    reflections: list[Reflection] = field(default_factory=list)
    weaknesses: list[str] = field(default_factory=list)
    improvements: list[str] = field(default_factory=list)
    discoveries: list[str] = field(default_factory=list)
    error: str | None = None


class ReflectionEngine:
    """
    First reflection layer of the QIP self-developing brain.

    It analyzes completed executions and produces structured
    observations, weaknesses, discoveries and improvements.

    It does NOT modify source code.
    """

    def reflect(
        self,
        report: ExecutionReport | None = None,
        consensus: ConsensusResult | None = None,
    ) -> ReflectionResult:

        if report is None and consensus is None:
            return ReflectionResult(
                success=False,
                error="No execution result supplied.",
            )

        reflections: list[Reflection] = []
        weaknesses: list[str] = []
        improvements: list[str] = []
        discoveries: list[str] = []

        try:

            if report is not None:

                if report.status != "success":

                    weakness = (
                        f"Execution finished with status "
                        f"'{report.status}'."
                    )

                    weaknesses.append(weakness)

                    reflections.append(
                        Reflection(
                            category="weakness",
                            title="Execution failure",
                            content=weakness,
                            confidence=0.95,
                            importance=0.9,
                            evidence=[report.status],
                        )
                    )

                if report.successful_providers == 0:

                    weakness = (
                        "No provider produced a successful response."
                    )

                    weaknesses.append(weakness)

                    reflections.append(
                        Reflection(
                            category="weakness",
                            title="Provider availability failure",
                            content=weakness,
                            confidence=1.0,
                            importance=1.0,
                            evidence=["successful_providers=0"],
                        )
                    )

                if report.disagreements:

                    content = (
                        "Provider disagreement was detected: "
                        + " | ".join(
                            report.disagreements
                        )
                    )

                    reflections.append(
                        Reflection(
                            category="observation",
                            title="Provider disagreement",
                            content=content,
                            confidence=0.85,
                            importance=0.7,
                            evidence=report.disagreements[:10],
                        )
                    )

                    improvements.append(
                        "Investigate provider disagreement "
                        "before treating consensus as highly reliable."
                    )

                if report.confidence < 0.5:

                    weakness = (
                        "Final execution confidence is below 0.5."
                    )

                    weaknesses.append(weakness)

                    reflections.append(
                        Reflection(
                            category="weakness",
                            title="Low confidence",
                            content=weakness,
                            confidence=0.95,
                            importance=0.85,
                            evidence=[
                                f"confidence={report.confidence}"
                            ],
                        )
                    )

                    improvements.append(
                        "Improve verification or provider selection "
                        "for low-confidence executions."
                    )

                if report.providers_used > 1:

                    discoveries.append(
                        "QIP used multiple providers for this execution."
                    )

                    reflections.append(
                        Reflection(
                            category="discovery",
                            title="Multi-provider execution",
                            content=(
                                "Multiple providers participated "
                                "in the execution."
                            ),
                            confidence=1.0,
                            importance=0.5,
                            evidence=[
                                f"providers_used={report.providers_used}"
                            ],
                        )
                    )

            if consensus is not None:

                if consensus.successful_providers == 0:

                    weaknesses.append(
                        "Consensus was produced without a successful provider."
                    )

                if consensus.disagreements:

                    improvements.append(
                        "Strengthen consensus verification when "
                        "provider responses disagree."
                    )

                if consensus.confidence >= 0.8:

                    discoveries.append(
                        "Consensus confidence was high."
                    )

                elif consensus.confidence < 0.5:

                    weaknesses.append(
                        "Consensus confidence was low."
                    )

            return ReflectionResult(
                success=True,
                reflections=reflections,
                weaknesses=list(dict.fromkeys(weaknesses)),
                improvements=list(dict.fromkeys(improvements)),
                discoveries=list(dict.fromkeys(discoveries)),
            )

        except Exception as exc:

            return ReflectionResult(
                success=False,
                reflections=reflections,
                weaknesses=weaknesses,
                improvements=improvements,
                discoveries=discoveries,
                error=str(exc),
            )


reflection_engine = ReflectionEngine()

