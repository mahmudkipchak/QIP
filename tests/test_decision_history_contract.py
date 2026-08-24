from backend.app.memory.database import Base, engine
from backend.app.memory.memory_manager import memory_manager


def test_decision_history_contract():

    Base.metadata.create_all(bind=engine)

    event = memory_manager.record_development(
        event_type="decision",
        title="Use procedural memory",
        description="Connected skills and procedures to MemoryManager.",
        reason="Agents need reusable operational knowledge.",
        component="memory_manager",
        result="Procedural memory is accessible through MemoryManager.",
        version="51E",
    )

    try:
        assert event.event_type == "decision"
        assert event.title == "Use procedural memory"
        assert event.description == (
            "Connected skills and procedures to MemoryManager."
        )
        assert event.reason == (
            "Agents need reusable operational knowledge."
        )
        assert event.component == "memory_manager"
        assert event.result == (
            "Procedural memory is accessible through MemoryManager."
        )
        assert event.version == "51E"

    finally:
        memory_manager.delete_development_event(event.id)
