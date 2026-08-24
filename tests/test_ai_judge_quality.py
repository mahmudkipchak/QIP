
from backend.app.providers.ai_judge import ai_judge
from backend.app.providers.provider_response import ProviderResponse
from backend.app.providers.evaluation_result import EvaluationResult


def test_ai_judge_uses_task_aware_evaluation():

    response = ProviderResponse(
        provider="test",
        model="test-model",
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
    assert 0.0 <= result.factuality <= 1.0
    assert 0.0 <= result.completeness <= 1.0
    assert 0.0 <= result.consistency <= 1.0
    assert 0.0 <= result.relevance <= 1.0

    assert "code" in result.reasoning


def test_ai_judge_rejects_low_quality_response():

    response = ProviderResponse(
        provider="test",
        model="test-model",
        text="x",
        success=True,
        latency=1.0,
        confidence=0.0,
    )

    result = ai_judge.judge(
        response,
        task_type="code",
    )

    assert result.score < 0.60
    assert result.verified is False


def test_ai_judge_accepts_high_quality_response():

    response = ProviderResponse(
        provider="test",
        model="test-model",
        text=(
            "Python is a high-level programming language "
            "used for software development, automation, "
            "data analysis, and artificial intelligence."
        ),
        success=True,
        latency=1.0,
        confidence=1.0,
    )

    result = ai_judge.judge(
        response,
        task_type="code",
    )

    assert result.score >= 0.60
    assert result.verified is True
