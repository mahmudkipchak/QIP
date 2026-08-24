from backend.app.memory.database import Base, engine
from backend.app.memory.development_history import development_history


def test_development_history_crud():

    Base.metadata.create_all(bind=engine)

    event = development_history.record(
        event_type="implementation",
        title="Procedural Memory",
        description="Added skills and procedures memory.",
        component="memory",
        result="Implemented",
        version="1.0",
    )

    try:
        assert event.id is not None
        assert event.event_type == "implementation"

        loaded = development_history.get(event.id)

        assert loaded is not None
        assert loaded.title == "Procedural Memory"

        events = development_history.list(
            event_type="implementation",
            component="memory",
        )

        assert any(
            item.id == event.id
            for item in events
        )

    finally:
        assert development_history.delete(
            event.id
        ) is True

        assert development_history.get(
            event.id
        ) is None
