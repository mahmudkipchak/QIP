from types import SimpleNamespace

from backend.app.intelligence.execution_plan import ExecutionPlan
from backend.app.orchestrator.task import Task
from backend.app.orchestrator.executor import executor

from backend.app.providers.provider_request import ProviderRequest
from backend.app.providers.provider_response import ProviderResponse

from backend.app.providers.evaluation_result import EvaluationResult
from backend.app.providers.consensus_result import ConsensusResult

from backend.app.providers.performance.provider_performance_memory import (
    ProviderPerformanceMemory,
)


def test_executor_records_provider_performance(monkeypatch):

    plan = ExecutionPlan(
        prompt="Write Python code to calculate factorial.",
        request=ProviderRequest(
            prompt="Write Python code to calculate factorial.",
            messages=[
                {
                    "role": "user",
                    "content": "Write Python code to calculate factorial.",
                }
            ],
            max_tokens=50,
        ),
        providers=["test_executor_provider"],
        metadata={
            "request_type": "code",
        },
        use_memory=False,
    )

    task = Task(
        plan=plan,
    )

    context = SimpleNamespace(
        tool_results=[],
        messages=[],
        provider_responses=[],
        consensus=None,
        response="",
    )

    monkeypatch.setattr(
        "backend.app.orchestrator.executor.context_builder.build",
        lambda task: context,
    )

    monkeypatch.setattr(
        "backend.app.orchestrator.executor.workflow_builder.build",
        lambda plan: SimpleNamespace(),
    )

    monkeypatch.setattr(
        "backend.app.orchestrator.executor.WorkflowRuntime",
        lambda workflow: SimpleNamespace(),
    )

    monkeypatch.setattr(
        "backend.app.orchestrator.executor.workflow_executor.execute",
        lambda runtime, context: context,
    )

    monkeypatch.setattr(
        "backend.app.orchestrator.executor.prompt_builder.build",
        lambda context: [
            {
                "role": "user",
                "content": plan.prompt,
            }
        ],
    )

    provider_response = ProviderResponse(
        provider="test_executor_provider",
        model="test-model",
        text="def factorial(n): return 1 if n == 0 else n * factorial(n - 1)",
        success=True,
        latency=1.25,
        confidence=0.95,
    )

    monkeypatch.setattr(
        "backend.app.orchestrator.executor.multi_provider_executor.execute",
        lambda providers, request: [
            provider_response
        ],
    )

    monkeypatch.setattr(
        "backend.app.orchestrator.executor.response_collector.collect",
        lambda responses: responses,
    )

    evaluation = EvaluationResult(
        provider="test_executor_provider",
        score=0.93,
        confidence=0.95,
        factuality=0.94,
        completeness=0.92,
        consistency=0.93,
        latency_score=0.90,
        reasoning="Test evaluation.",
    )

    consensus = ConsensusResult(
        answer=provider_response.text,
        confidence=0.93,
        winner="test_executor_provider",
        disagreements=[],
        evaluations=[evaluation],
        providers_used=1,
        successful_providers=1,
    )

    monkeypatch.setattr(
        "backend.app.orchestrator.executor.consensus_engine.build",
        lambda responses: consensus,
    )

    monkeypatch.setattr(
        "backend.app.orchestrator.executor.response_verifier.verify",
        lambda consensus: consensus,
    )

    executor.execute(
        task,
    )

    performance = ProviderPerformanceMemory()

    profile = performance.get(
        "test_executor_provider",
        "code",
    )

    print("\nEXECUTOR PERFORMANCE PROFILE:")
    print(profile)

    assert profile.requests == 1
    assert profile.successes == 1
    assert profile.failures == 0

    assert profile.model == "test-model"

    assert profile.avg_latency == 1.25
    assert profile.avg_quality == 0.93
    assert profile.avg_factuality == 0.94
    assert profile.avg_completeness == 0.92
    assert profile.avg_consistency == 0.93

    assert profile.success_rate == 1.0


def test_executor_records_failed_provider(monkeypatch):

    plan = ExecutionPlan(
        prompt="Write Python code.",
        request=ProviderRequest(
            prompt="Write Python code.",
            messages=[
                {
                    "role": "user",
                    "content": "Write Python code.",
                }
            ],
            max_tokens=20,
        ),
        providers=["test_executor_failed"],
        metadata={
            "request_type": "code",
        },
        use_memory=False,
    )

    task = Task(
        plan=plan,
    )

    context = SimpleNamespace(
        tool_results=[],
        messages=[],
        provider_responses=[],
        consensus=None,
        response="",
    )

    monkeypatch.setattr(
        "backend.app.orchestrator.executor.context_builder.build",
        lambda task: context,
    )

    monkeypatch.setattr(
        "backend.app.orchestrator.executor.workflow_builder.build",
        lambda plan: SimpleNamespace(),
    )

    monkeypatch.setattr(
        "backend.app.orchestrator.executor.WorkflowRuntime",
        lambda workflow: SimpleNamespace(),
    )

    monkeypatch.setattr(
        "backend.app.orchestrator.executor.workflow_executor.execute",
        lambda runtime, context: context,
    )

    monkeypatch.setattr(
        "backend.app.orchestrator.executor.prompt_builder.build",
        lambda context: [
            {
                "role": "user",
                "content": plan.prompt,
            }
        ],
    )

    provider_response = ProviderResponse(
        provider="test_executor_failed",
        model="test-model",
        text="",
        success=False,
        latency=2.0,
        confidence=0.0,
        error="Test provider failure.",
    )

    monkeypatch.setattr(
        "backend.app.orchestrator.executor.multi_provider_executor.execute",
        lambda providers, request: [
            provider_response
        ],
    )

    monkeypatch.setattr(
        "backend.app.orchestrator.executor.response_collector.collect",
        lambda responses: responses,
    )

    consensus = ConsensusResult(
        answer="",
        confidence=0.0,
        winner="test_executor_failed",
        disagreements=[],
        evaluations=[],
        providers_used=1,
        successful_providers=0,
    )

    monkeypatch.setattr(
        "backend.app.orchestrator.executor.consensus_engine.build",
        lambda responses: consensus,
    )

    monkeypatch.setattr(
        "backend.app.orchestrator.executor.response_verifier.verify",
        lambda consensus: consensus,
    )

    executor.execute(
        task,
    )

    performance = ProviderPerformanceMemory()

    profile = performance.get(
        "test_executor_failed",
        "code",
    )

    print("\nFAILED EXECUTOR PROFILE:")
    print(profile)

    assert profile.requests == 1
    assert profile.successes == 0
    assert profile.failures == 1
    assert profile.success_rate == 0.0

