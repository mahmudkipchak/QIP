from backend.app.intelligence.reflection_engine import reflection_engine
from backend.app.memory.brain_memory_store import brain_memory_store


class ReflectionMemoryBridge:
    """
    Converts reflections into persistent QIP brain memories.

    Reflection Engine analyzes.
    Brain Memory Store persists.
    """

    def process(self, result) -> int:

        if not result.success:
            return 0

        saved = 0

        for reflection in result.reflections:

            brain_memory_store.save(
                memory_type=reflection.category,
                title=reflection.title,
                content=reflection.content,
                source="reflection_engine",
                source_type="internal",
                confidence=reflection.confidence,
                importance=reflection.importance,
            )

            saved += 1

        for weakness in result.weaknesses:

            brain_memory_store.save(
                memory_type="weakness",
                title="Detected weakness",
                content=weakness,
                source="reflection_engine",
                source_type="internal",
                confidence=0.9,
                importance=0.9,
            )

            saved += 1

        for improvement in result.improvements:

            brain_memory_store.save(
                memory_type="improvement",
                title="Suggested improvement",
                content=improvement,
                source="reflection_engine",
                source_type="internal",
                confidence=0.85,
                importance=0.85,
            )

            saved += 1

        for discovery in result.discoveries:

            brain_memory_store.save(
                memory_type="discovery",
                title="Detected discovery",
                content=discovery,
                source="reflection_engine",
                source_type="internal",
                confidence=0.9,
                importance=0.7,
            )

            saved += 1

        return saved


reflection_memory_bridge = ReflectionMemoryBridge()
