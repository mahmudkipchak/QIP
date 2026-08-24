from backend.app.providers.performance.provider_performance_memory import (
    ProviderPerformanceMemory,
)


def test_performance_memory_starts_neutral():

    memory = ProviderPerformanceMemory()

    score = memory.score(
        provider="test_provider",
        task_type="code",
    )

    assert score == 0.5


def test_performance_memory_records_result():

    memory = ProviderPerformanceMemory()

    profile = memory.record(
        provider="test_provider",
        task_type="code",
        model="test-model",
        success=True,
        latency=2.0,
        quality=0.9,
        factuality=0.9,
        completeness=0.8,
        consistency=0.9,
    )

    assert profile.requests == 1
    assert profile.successes == 1
    assert profile.failures == 0
    assert profile.model == "test-model"
    assert profile.success_rate == 1.0


def test_performance_memory_updates_average():

    memory = ProviderPerformanceMemory()

    memory.record(
        provider="test_average",
        task_type="chat",
        model="test-model",
        success=True,
        latency=2.0,
        quality=0.8,
        factuality=0.8,
        completeness=0.8,
        consistency=0.8,
    )

    profile = memory.record(
        provider="test_average",
        task_type="chat",
        model="test-model",
        success=True,
        latency=4.0,
        quality=1.0,
        factuality=1.0,
        completeness=1.0,
        consistency=1.0,
    )

    assert profile.requests == 2
    assert profile.successes == 2
    assert profile.avg_latency == 3.0
    assert profile.avg_quality == 0.9


def test_performance_memory_is_task_specific():

    memory = ProviderPerformanceMemory()

    memory.record(
        provider="test_task",
        task_type="code",
        model="code-model",
        success=True,
        latency=2.0,
        quality=0.95,
    )

    code_profile = memory.get(
        "test_task",
        "code",
    )

    chat_profile = memory.get(
        "test_task",
        "chat",
    )

    assert code_profile.requests == 1
    assert chat_profile.requests == 0


def test_performance_memory_persists():

    memory1 = ProviderPerformanceMemory()

    memory1.record(
        provider="test_persistent",
        task_type="knowledge",
        model="persistent-model",
        success=True,
        latency=1.5,
        quality=0.91,
    )

    memory2 = ProviderPerformanceMemory()

    profile = memory2.get(
        "test_persistent",
        "knowledge",
    )

    assert profile.requests == 1
    assert profile.model == "persistent-model"
    assert profile.avg_quality == 0.91
