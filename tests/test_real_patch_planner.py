import pytest

from backend.app.core.kernel import kernel
from backend.app.intelligence.patch_planner import patch_planner
from backend.app.providers.provider_manager import provider_manager


def test_real_lmstudio_patch_planner():

    kernel.start()

    if not provider_manager.exists("lmstudio"):
        pytest.skip("LM Studio provider is not registered.")

    provider = provider_manager.get("lmstudio")

    source_code = (
        "value = 10\n"
        "result = value + '5'\n"
        "print(result)\n"
    )

    diagnosis = {
        "error_type": "TypeError",
        "line": 2,
        "message": (
            "unsupported operand type(s) "
            "for +: 'int' and 'str'"
        ),
    }

    patch = patch_planner.plan(
        provider=provider,
        prompt="Fix the Python error.",
        source_code=source_code,
        diagnosis=diagnosis,
    )

    assert patch.path
    assert patch.line >= 1
    assert patch.content
