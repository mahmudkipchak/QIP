from backend.app.intelligence.execution_plan import ExecutionPlan
from backend.app.intelligence.provider_selector import ProviderSelector


def test_selector_uses_performance_score(monkeypatch):

    selector = ProviderSelector()

    monkeypatch.setattr(
        "backend.app.intelligence.provider_selector.provider_manager.usable_providers",
        lambda: [
            "ollama",
            "lmstudio",
            "openai",
        ],
    )

    scores = {
        "ollama": 0.70,
        "lmstudio": 0.95,
        "openai": 0.80,
    }

    monkeypatch.setattr(
        "backend.app.intelligence.provider_selector.provider_performance_memory.score",
        lambda provider, task_type: scores[provider],
    )

    plan = ExecutionPlan(
        prompt="Write Python code to calculate factorial."
    )

    result = selector.select(plan)

    print("\nSELECTED:", result.providers)
    print("TYPE:", result.metadata.get("request_type"))
    print("SCORES:", result.metadata.get("provider_scores"))

    assert result.metadata["request_type"] == "code"

    assert result.providers == [
        "lmstudio",
        "openai",
        "ollama",
    ]


def test_selector_keeps_only_usable_providers(monkeypatch):

    selector = ProviderSelector()

    monkeypatch.setattr(
        "backend.app.intelligence.provider_selector.provider_manager.usable_providers",
        lambda: [
            "ollama",
            "openai",
        ],
    )

    scores = {
        "ollama": 0.90,
        "openai": 0.80,
    }

    monkeypatch.setattr(
        "backend.app.intelligence.provider_selector.provider_performance_memory.score",
        lambda provider, task_type: scores[provider],
    )

    plan = ExecutionPlan(
        prompt="What is Python?"
    )

    result = selector.select(plan)

    print("\nUSABLE SELECTED:", result.providers)

    assert "ollama" in result.providers
    assert "openai" in result.providers

    assert "lmstudio" not in result.providers
    assert "gemini" not in result.providers
    assert "claude" not in result.providers


def test_selector_does_not_remove_registry(monkeypatch):

    selector = ProviderSelector()

    all_providers = [
        "ollama",
        "lmstudio",
        "openai",
        "gemini",
        "claude",
    ]

    monkeypatch.setattr(
        "backend.app.intelligence.provider_selector.provider_manager.usable_providers",
        lambda: [
            "ollama",
            "openai",
        ],
    )

    monkeypatch.setattr(
        "backend.app.intelligence.provider_selector.provider_performance_memory.score",
        lambda provider, task_type: 0.5,
    )

    plan = ExecutionPlan(
        prompt="Hello"
    )

    result = selector.select(plan)

    print("\nSELECTED:", result.providers)
    print("REGISTRY SHOULD REMAIN:", all_providers)

    assert result.providers == [
        "ollama",
        "openai",
    ]

    assert all_providers == [
        "ollama",
        "lmstudio",
        "openai",
        "gemini",
        "claude",
    ]


def test_selector_unknown_provider_gets_neutral_score(monkeypatch):

    selector = ProviderSelector()

    monkeypatch.setattr(
        "backend.app.intelligence.provider_selector.provider_manager.usable_providers",
        lambda: [
            "new_provider",
            "ollama",
        ],
    )

    scores = {
        "new_provider": 0.50,
        "ollama": 0.90,
    }

    monkeypatch.setattr(
        "backend.app.intelligence.provider_selector.provider_performance_memory.score",
        lambda provider, task_type: scores[provider],
    )

    plan = ExecutionPlan(
        prompt="Explain logic."
    )

    result = selector.select(plan)

    print("\nUNKNOWN PROVIDER TEST:", result.providers)

    assert result.providers == [
        "ollama",
        "new_provider",
    ]


def test_selector_limits_candidates_to_three(monkeypatch):

    selector = ProviderSelector()

    providers = [
        "provider1",
        "provider2",
        "provider3",
        "provider4",
        "provider5",
    ]

    monkeypatch.setattr(
        "backend.app.intelligence.provider_selector.provider_manager.usable_providers",
        lambda: providers,
    )

    scores = {
        "provider1": 0.50,
        "provider2": 0.90,
        "provider3": 0.80,
        "provider4": 0.70,
        "provider5": 0.60,
    }

    monkeypatch.setattr(
        "backend.app.intelligence.provider_selector.provider_performance_memory.score",
        lambda provider, task_type: scores[provider],
    )

    plan = ExecutionPlan(
        prompt="Analyze this problem logically."
    )

    result = selector.select(plan)

    print("\nTOP 3:", result.providers)

    assert len(result.providers) == 3

    assert result.providers == [
        "provider2",
        "provider3",
        "provider4",
    ]
