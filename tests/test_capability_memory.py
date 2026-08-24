from backend.app.memory.database import Base, engine
from backend.app.memory.capability_memory import capability_memory


def test_capability_crud():

    Base.metadata.create_all(bind=engine)

    capability = capability_memory.create(
        name="__pytest_capability__",
        category="reasoning",
        description="Test reasoning capability",
        available=True,
        confidence=0.85,
        source="pytest",
        limitations="Test limitation",
    )

    try:
        assert capability.id is not None
        assert capability.name == "__pytest_capability__"
        assert capability.confidence == 0.85
        assert capability.available is True

        loaded = capability_memory.get(capability.id)

        assert loaded is not None
        assert loaded.name == "__pytest_capability__"

        by_name = capability_memory.get_by_name(
            "__pytest_capability__"
        )

        assert by_name is not None
        assert by_name.id == capability.id

        items = capability_memory.list(
            category="reasoning"
        )

        assert any(
            item.id == capability.id
            for item in items
        )

        updated = capability_memory.update(
            capability.id,
            confidence=0.95,
            limitations="Updated limitation",
        )

        assert updated.confidence == 0.95
        assert updated.limitations == "Updated limitation"

    finally:
        assert capability_memory.delete(
            capability.id
        ) is True

        assert capability_memory.get(
            capability.id
        ) is None
