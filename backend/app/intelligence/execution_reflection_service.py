from backend.app.intelligence.reflection_engine import reflection_engine
from backend.app.intelligence.reflection_memory_bridge import (
    reflection_memory_bridge,
)


class ExecutionReflectionService:
    """
    Runs reflection after a completed QIP execution
    and persists the resulting knowledge.
    """

    def process(self, report) -> int:

        result = reflection_engine.reflect(
            report=report,
        )

        if not result.success:
            return 0

        return reflection_memory_bridge.process(
            result,
        )


execution_reflection_service = ExecutionReflectionService()
