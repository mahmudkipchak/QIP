from pathlib import Path

from backend.app.memory.database import Base, engine
from backend.app.memory.capability_memory import capability_memory
import backend.app.models.capability_model
import backend.app.models.world_research_model


ROOT = Path(__file__).resolve().parents[3]


def discover():

    Base.metadata.create_all(bind=engine)

    capabilities = []

    groups = {
        "agents": ROOT / "backend" / "app" / "agents",
        "intelligence": ROOT / "backend" / "app" / "intelligence",
        "tools": ROOT / "backend" / "app" / "tools",
        "knowledge": ROOT / "backend" / "app" / "knowledge",
        "providers": ROOT / "backend" / "app" / "providers",
        "memory": ROOT / "backend" / "app" / "memory",
    }

    for category, path in groups.items():

        if not path.exists():
            continue

        for file in path.rglob("*.py"):

            if file.name.startswith("__"):
                continue

            relative = file.relative_to(ROOT).as_posix()

            name = f"{category}:{file.stem}"

            existing = capability_memory.get_by_name(name)

            if existing is not None:
                capabilities.append(existing)
                continue

            capability = capability_memory.create(
                name=name,
                category=category,
                description=(
                    f"QIP component discovered at {relative}"
                ),
                available=True,
                confidence=0.5,
                source="filesystem_discovery",
            )

            capabilities.append(capability)

    return capabilities


if __name__ == "__main__":
    items = discover()

    print("DISCOVERED:", len(items))

    for item in items:
        print(
            item.id,
            item.category,
            item.name,
        )
