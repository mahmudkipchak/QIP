from backend.app.intelligence.patch_planner import (
    patch_planner,
)


def test_patch_planner_parses_single_line_patch():

    response = """{
        "path": "broken.py",
        "line": 2,
        "content": "result = value + 5"
    }"""

    patch = patch_planner.parse(
        response,
    )

    assert patch.path == "broken.py"
    assert patch.line == 2
    assert patch.content == "result = value + 5"
import pytest

from backend.app.intelligence.patch_planner import (
    patch_planner,
)


def test_patch_planner_rejects_invalid_json():

    with pytest.raises(ValueError):
        patch_planner.parse(
            "this is not valid json"
        )


def test_patch_planner_rejects_missing_path():

    response = """{
        "line": 2,
        "content": "result = value + 5"
    }"""

    with pytest.raises(ValueError):
        patch_planner.parse(response)
from backend.app.intelligence.patch_planner import (
    patch_planner,
)
from backend.app.providers.provider_response import (
    ProviderResponse,
)


class FakeProvider:

    def chat(self, request):

        return ProviderResponse(
            provider="fake",
            model="test-model",
            text="""{
                "path": "broken.py",
                "line": 2,
                "content": "result = value + 5"
            }""",
            success=True,
            latency=0.01,
        )


def test_patch_planner_creates_patch_from_provider():

    patch = patch_planner.plan(
        provider=FakeProvider(),
        prompt="Fix the TypeError.",
        source_code=(
            "value = 10\n"
            "result = value + '5'\n"
            "print(result)\n"
        ),
        diagnosis={
            "error_type": "TypeError",
            "line": 2,
            "message": (
                "unsupported operand type(s) "
                "for +: 'int' and 'str'"
            ),
        },
    )

    assert patch.path == "broken.py"
    assert patch.line == 2
    assert patch.content == "result = value + 5"
from backend.app.intelligence.patch_planner import (
    patch_planner,
)
from backend.app.providers.provider_response import (
    ProviderResponse,
)
from backend.app.providers.provider_request import (
    ProviderRequest,
)


class FakeProvider:

    def __init__(self):
        self.request = None

    def chat(self, request):

        self.request = request

        return ProviderResponse(
            provider="fake",
            model="test-model",
            text="""{
                "path": "broken.py",
                "line": 2,
                "content": "result = value + 5"
            }""",
            success=True,
            latency=0.01,
        )


def test_patch_planner_uses_provider_request():

    provider = FakeProvider()

    patch_planner.plan(
        provider=provider,
        prompt="Fix the TypeError.",
        source_code=(
            "value = 10\n"
            "result = value + '5'\n"
            "print(result)\n"
        ),
        diagnosis={
            "error_type": "TypeError",
            "line": 2,
            "message": "unsupported operand type(s)",
        },
    )

    assert isinstance(
        provider.request,
        ProviderRequest,
    )

    assert provider.request.temperature == 0.0
    assert provider.request.max_tokens == 2048
    assert provider.request.messages
