from backend.app.intelligence.development_agent_adapter import (
    DevelopmentAgentAdapter,
)
from backend.app.intelligence.development_agent_request import (
    DevelopmentAgentRequest,
)
from backend.app.providers.provider_response import (
    ProviderResponse,
)


def test_development_agent_records_provider_failures(
    monkeypatch,
):

    adapter = DevelopmentAgentAdapter()

    request = DevelopmentAgentRequest(
        system_instruction="Analyze only.",
        task_instruction="Find the root cause.",
        evidence=["test evidence"],
        acceptance_criteria=[
            "Identify root cause.",
        ],
        allowed_actions=[
            "inspect code",
        ],
        forbidden_actions=[
            "modify code",
        ],
    )

    responses = [
        ProviderResponse(
            provider="ollama",
            model="qwen2.5:3b",
            text="",
            success=False,
            latency=30.0,
            confidence=0.0,
            error="Provider timeout.",
        ),
        ProviderResponse(
            provider="lmstudio",
            model="google/gemma-4-e4b",
            text="Analysis result.",
            success=True,
            latency=10.0,
            confidence=0.8,
        ),
    ]

    recorded = {}

    class FakeExecutor:

        def execute(
            self,
            providers,
            request,
        ):
            return responses

    class FakeRecorder:

        def record(
            self,
            task_type,
            responses,
            evaluations,
        ):
            recorded["task_type"] = task_type
            recorded["responses"] = responses
            recorded["evaluations"] = evaluations

    monkeypatch.setattr(
        "backend.app.intelligence.development_agent_adapter.multi_provider_executor",
        FakeExecutor(),
    )

    monkeypatch.setattr(
        "backend.app.intelligence.development_agent_adapter.performance_recorder",
        FakeRecorder(),
    )

    result = adapter.execute(
        providers=[
            "ollama",
            "lmstudio",
        ],
        request=request,
    )

    assert result.success is True
    assert result.status == "analysis_received"

    assert recorded["task_type"] == "development"
    assert recorded["responses"] == responses
    assert recorded["evaluations"] == []

    assert len(recorded["responses"]) == 2
    assert recorded["responses"][0].success is False
    assert recorded["responses"][1].success is True


def test_development_agent_records_all_provider_failures(
    monkeypatch,
):

    adapter = DevelopmentAgentAdapter()

    request = DevelopmentAgentRequest(
        system_instruction="Analyze only.",
        task_instruction="Find the root cause.",
        evidence=["test evidence"],
        acceptance_criteria=[
            "Identify root cause.",
        ],
        allowed_actions=[
            "inspect code",
        ],
        forbidden_actions=[
            "modify code",
        ],
    )

    responses = [
        ProviderResponse(
            provider="ollama",
            model="qwen2.5:3b",
            text="",
            success=False,
            latency=30.0,
            confidence=0.0,
            error="Provider timeout.",
        ),
        ProviderResponse(
            provider="lmstudio",
            model="google/gemma-4-e4b",
            text="",
            success=False,
            latency=30.0,
            confidence=0.0,
            error="Provider timeout.",
        ),
    ]

    recorded = {}

    class FakeExecutor:

        def execute(
            self,
            providers,
            request,
        ):
            return responses

    class FakeRecorder:

        def record(
            self,
            task_type,
            responses,
            evaluations,
        ):
            recorded["task_type"] = task_type
            recorded["responses"] = responses
            recorded["evaluations"] = evaluations

    monkeypatch.setattr(
        "backend.app.intelligence.development_agent_adapter.multi_provider_executor",
        FakeExecutor(),
    )

    monkeypatch.setattr(
        "backend.app.intelligence.development_agent_adapter.performance_recorder",
        FakeRecorder(),
    )

    result = adapter.execute(
        providers=[
            "ollama",
            "lmstudio",
        ],
        request=request,
    )

    assert result.success is False
    assert result.status == "all_providers_failed"

    assert recorded["task_type"] == "development"
    assert recorded["responses"] == responses
    assert recorded["evaluations"] == []

    assert all(
        not response.success
        for response in recorded["responses"]
    )


print("DEVELOPMENT_AGENT_PERFORMANCE_REGRESSION_TEST_READY")
