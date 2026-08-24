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


def test_patch_planner_includes_experience_context():

    provider = FakeProvider()

    experience = """
Previous successful repair:

{
    "error_type": "TypeError",
    "successful_patch": {
        "path": "broken.py",
        "line": 2,
        "content": "result = value + 5"
    }
}
"""

    patch = patch_planner.plan(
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
        experience_context=experience,
    )

    assert patch.content == "result = value + 5"

    assert isinstance(
        provider.request,
        ProviderRequest,
    )

    assert (
        "Previous successful repair"
        in provider.request.prompt
    )

    assert (
        "result = value + 5"
        in provider.request.prompt
    )
