from backend.app.providers.performance.provider_performance_memory import (
    ProviderPerformanceMemory,
)

from backend.app.providers.performance.performance_recorder import (
    PerformanceRecorder,
)

from backend.app.providers.provider_response import (
    ProviderResponse,
)

from backend.app.providers.evaluation_result import (
    EvaluationResult,
)


def test_performance_recorder_saves_provider_result():

    recorder = PerformanceRecorder()

    responses = [
        ProviderResponse(
            provider="test_recorder",
            model="test-model",
            text="Test answer",
            success=True,
            latency=2.5,
            confidence=0.9,
        )
    ]

    evaluations = [
        EvaluationResult(
            provider="test_recorder",
            score=0.92,
            confidence=0.9,
            factuality=0.95,
            completeness=0.90,
            consistency=0.91,
            latency_score=0.80,
            reasoning="Test evaluation.",
        )
    ]

    recorder.record(
        task_type="code",
        responses=responses,
        evaluations=evaluations,
    )

    memory = ProviderPerformanceMemory()

    profile = memory.get(
        "test_recorder",
        "code",
    )

    print("\nPROFILE:", profile)

    assert profile.requests == 1
    assert profile.successes == 1
    assert profile.failures == 0
    assert profile.model == "test-model"

    assert profile.avg_quality == 0.92
    assert profile.avg_factuality == 0.95
    assert profile.avg_completeness == 0.90
    assert profile.avg_consistency == 0.91


def test_performance_recorder_records_failed_provider():

    recorder = PerformanceRecorder()

    responses = [
        ProviderResponse(
            provider="test_failed_recorder",
            model="test-model",
            text="",
            success=False,
            latency=3.0,
            confidence=0.0,
            error="Connection failed.",
        )
    ]

    recorder.record(
        task_type="chat",
        responses=responses,
        evaluations=[],
    )

    memory = ProviderPerformanceMemory()

    profile = memory.get(
        "test_failed_recorder",
        "chat",
    )

    print("\nFAILED PROFILE:", profile)

    assert profile.requests == 1
    assert profile.successes == 0
    assert profile.failures == 1
    assert profile.success_rate == 0.0


def test_performance_recorder_handles_multiple_providers():

    recorder = PerformanceRecorder()

    responses = [
        ProviderResponse(
            provider="test_multi_a",
            model="model-a",
            text="Answer A",
            success=True,
            latency=2.0,
        ),
        ProviderResponse(
            provider="test_multi_b",
            model="model-b",
            text="Answer B",
            success=True,
            latency=4.0,
        ),
    ]

    evaluations = [
        EvaluationResult(
            provider="test_multi_a",
            score=0.90,
            confidence=0.9,
            factuality=0.90,
            completeness=0.90,
            consistency=0.90,
            latency_score=0.90,
        ),
        EvaluationResult(
            provider="test_multi_b",
            score=0.70,
            confidence=0.7,
            factuality=0.70,
            completeness=0.70,
            consistency=0.70,
            latency_score=0.70,
        ),
    ]

    recorder.record(
        task_type="reasoning",
        responses=responses,
        evaluations=evaluations,
    )

    memory = ProviderPerformanceMemory()

    profile_a = memory.get(
        "test_multi_a",
        "reasoning",
    )

    profile_b = memory.get(
        "test_multi_b",
        "reasoning",
    )

    assert profile_a.requests == 1
    assert profile_b.requests == 1

    assert profile_a.avg_quality == 0.90
    assert profile_b.avg_quality == 0.70

