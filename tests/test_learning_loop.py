from backend.app.intelligence.execution_plan import ExecutionPlan
from backend.app.intelligence.provider_selector import ProviderSelector

from backend.app.providers.performance.provider_performance_memory import (
    ProviderPerformanceMemory,
)


def test_learning_loop_changes_provider_ranking():

    memory = ProviderPerformanceMemory()
    selector = ProviderSelector()

    providers = [
        "learning_provider_a",
        "learning_provider_b",
    ]

    def usable_providers():
        return providers

    original_usable = (
        selector_provider_manager := __import__(
            "backend.app.intelligence.provider_selector",
            fromlist=["provider_manager"],
        ).provider_manager
    )

    original_method = (
        original_usable.usable_providers
    )

    original_usable.usable_providers = (
        usable_providers
    )

    try:

        # -------------------------------------------------
        # BEFORE LEARNING
        # -------------------------------------------------

        before_a = memory.score(
            "learning_provider_a",
            "code",
        )

        before_b = memory.score(
            "learning_provider_b",
            "code",
        )

        print(
            "\nBEFORE:",
            before_a,
            before_b,
        )

        assert before_a == 0.5
        assert before_b == 0.5

        # -------------------------------------------------
        # FIRST EXPERIENCE
        # -------------------------------------------------

        memory.record(
            provider="learning_provider_a",
            task_type="code",
            model="model-a",
            success=True,
            latency=1.0,
            quality=0.95,
            factuality=0.95,
            completeness=0.95,
            consistency=0.95,
        )

        memory.record(
            provider="learning_provider_b",
            task_type="code",
            model="model-b",
            success=True,
            latency=5.0,
            quality=0.60,
            factuality=0.60,
            completeness=0.60,
            consistency=0.60,
        )

        # -------------------------------------------------
        # AFTER LEARNING
        # -------------------------------------------------

        after_a = memory.score(
            "learning_provider_a",
            "code",
        )

        after_b = memory.score(
            "learning_provider_b",
            "code",
        )

        print(
            "\nAFTER:",
            after_a,
            after_b,
        )

        assert after_a > 0.5
        assert after_b > 0.5
        assert after_a > after_b

        # -------------------------------------------------
        # SECOND REQUEST
        # -------------------------------------------------

        plan = ExecutionPlan(
            prompt="Write Python code.",
        )

        result = selector.select(
            plan,
        )

        print(
            "\nSECOND REQUEST PROVIDER ORDER:",
            result.providers,
        )

        assert result.providers[0] == (
            "learning_provider_a"
        )

        assert result.providers[1] == (
            "learning_provider_b"
        )

    finally:

        original_usable.usable_providers = (
            original_method
        )
