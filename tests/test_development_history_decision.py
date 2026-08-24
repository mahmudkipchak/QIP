from backend.app.memory.database import Base, engine
from backend.app.memory.memory_manager import memory_manager


def test_development_history_records_decision():

    Base.metadata.create_all(bind=engine)

    event = memory_manager.record_development(
        event_type="decision",
        title="Use procedural memory",
        description="Connected skills and procedures to MemoryManager.",
        component="memory_manager",
        result="Manager exposes procedural memory operations.",
        version="50G",
    )

    try:
        assert event.id is not None
        assert event.event_type == "decision"
        assert event.title == "Use procedural memory"
        assert event.component == "memory_manager"
        assert event.result == "Manager exposes procedural memory operations."
        assert event.version == "50G"

    finally:
        memory_manager.delete_development_event(event.id)
