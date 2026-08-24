import importlib
from pathlib import Path

from backend.app.memory.memory_manager import memory_manager


ROOT = Path(__file__).resolve().parents[3]


def probe():

    items = memory_manager.list_capabilities(
        limit=1000
    )

    checked = 0
    passed = 0
    failed = 0

    for item in items:

        if ":" not in item.name:
            continue

        category, module_name = item.name.split(":", 1)

        module_path = {
            "agent": "backend.app.agents",
            "intelligence": "backend.app.intelligence",
            "tool": "backend.app.tools",
            "knowledge": "backend.app.knowledge",
            "provider": "backend.app.providers",
            "memory": "backend.app.memory",
        }.get(category)

        if module_path is None:
            continue

        checked += 1

        try:
            importlib.import_module(
                f"{module_path}.{module_name}"
            )

            memory_manager.update_capability(
                item.id,
                available=True,
                confidence=0.8,
                verification_status="verified",
                functional_status="functional",
                limitations=None,
            )

            passed += 1

        except Exception as exc:

            memory_manager.update_capability(
                item.id,
                available=False,
                confidence=0.0,
                verification_status="failed",
                functional_status="non_functional",
                limitations=str(exc)[:1000],
            )

            failed += 1

    return checked, passed, failed


if __name__ == "__main__":
    checked, passed, failed = probe()

    print("CHECKED:", checked)
    print("PASSED:", passed)
    print("FAILED:", failed)
