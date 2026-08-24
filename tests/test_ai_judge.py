from backend.app.core.kernel import kernel
from backend.app.providers.ai_judge import ai_judge
from backend.app.providers.provider_response import ProviderResponse


def test_ai_judge_good_response():

    kernel.start()

    response = ProviderResponse(
        provider="test",
        model="test",
        text=(
            "Python is a programming language "
            "used for software development."
        ),
        success=True,
        latency=1.0,
        confidence=1.0,
    )

    result = ai_judge.judge(response)

    print("\n========== JUDGE GOOD ==========")
    print(result)
    print("================================")

    assert result.provider == "test"
    assert 0.0 <= result.score <= 1.0
    assert 0.0 <= result.factuality <= 1.0
    assert 0.0 <= result.completeness <= 1.0
    assert 0.0 <= result.consistency <= 1.0
    assert 0.0 <= result.relevance <= 1.0

    assert (
        result.reasoning
        != "Ollama Judge provider is unavailable."
    )


def test_ai_judge_empty_response():

    response = ProviderResponse(
        provider="test",
        model="test",
        text="",
        success=True,
        latency=1.0,
        confidence=1.0,
    )

    result = ai_judge.judge(response)

    assert result.score == 0.0
    assert result.factuality == 0.0
    assert result.completeness == 0.0
    assert result.verified is False


def test_ai_judge_failed_provider():

    response = ProviderResponse(
        provider="test",
        model="test",
        text="",
        success=False,
        latency=1.0,
        confidence=0.0,
        error="Provider failed.",
    )

    result = ai_judge.judge(response)

    assert result.score == 0.0
    assert result.verified is False
    assert "Provider failed." in result.reasoning
def test_ai_judge_accepts_task_type():

    response = ProviderResponse(
        provider="test",
        model="test",
        text=(
            "Python is a programming language "
            "used for software development."
        ),
        success=True,
        latency=1.0,
        confidence=1.0,
    )

    result = ai_judge.judge(
        response,
        task_type="code",
    )

    assert result.provider == "test"
    assert 0.0 <= result.score <= 1.0
    assert (
        "code"
        in result.reasoning
    )
