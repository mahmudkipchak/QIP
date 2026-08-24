from dataclasses import dataclass, field

from backend.app.memory.brain_memory_store import (
    brain_memory_store,
)


@dataclass(slots=True)
class ImprovementCandidate:
    title: str
    reason: str
    priority: float
    evidence: list[str] = field(
        default_factory=list,
    )


@dataclass(slots=True)
class ImprovementAnalysisResult:
    success: bool
    candidates: list[ImprovementCandidate] = field(
        default_factory=list,
    )
    error: str | None = None


class ImprovementAnalyzer:
    """
    Analyzes persistent brain memories and produces
    deduplicated improvement candidates.

    This component does NOT modify source code.
    """

    def analyze(
        self,
        limit: int = 50,
    ) -> ImprovementAnalysisResult:

        try:
            memories = brain_memory_store.list_recent(
                limit=limit,
            )

            grouped: dict[
                tuple[str, str],
                ImprovementCandidate,
            ] = {}

            for memory in memories:

                if memory.memory_type not in {
                    "weakness",
                    "improvement",
                }:
                    continue

                reason = memory.content.strip()

                if not reason:
                    continue

                key = (
                    memory.memory_type,
                    reason.lower(),
                )

                priority = min(
                    1.0,
                    memory.importance
                    * memory.confidence,
                )

                if key not in grouped:

                    title = (
                        f"Investigate: {memory.title}"
                        if memory.memory_type == "weakness"
                        else memory.title
                    )

                    grouped[key] = (
                        ImprovementCandidate(
                            title=title,
                            reason=reason,
                            priority=priority,
                            evidence=[
                                f"memory_id={memory.id}",
                            ],
                        )
                    )

                else:

                    candidate = grouped[key]

                    candidate.priority = max(
                        candidate.priority,
                        priority,
                    )

                    evidence = (
                        f"memory_id={memory.id}"
                    )

                    if evidence not in candidate.evidence:
                        candidate.evidence.append(
                            evidence
                        )

            candidates = list(
                grouped.values()
            )

            candidates.sort(
                key=lambda item: (
                    -item.priority,
                    item.title.lower(),
                )
            )

            return ImprovementAnalysisResult(
                success=True,
                candidates=candidates,
            )

        except Exception as exc:

            return ImprovementAnalysisResult(
                success=False,
                error=str(exc),
            )


improvement_analyzer = ImprovementAnalyzer()
