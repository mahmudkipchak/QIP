from backend.app.providers.ai_judge import ai_judge
from backend.app.providers.provider_response import ProviderResponse


def test_ai_judge_rejects_empty_content_even_with_high_confidence():

    response = ProviderResponse(
        provider="test",
        model="test-model",
        text="   ",
        success=True,
        latency=1.0,
        confidence=1.0,
    )

    result = ai_judge.judge(
        response,
        task_type="knowledge",
    )

    assert result.score == 0.0
    assert result.verified is False


def test_ai_judge_rejects_failed_provider_even_with_confidence():

    response = ProviderResponse(
        provider="test",
        model="test-model",
        text="This should not be accepted.",
        success=False,
        latency=1.0,
        confidence=1.0,
        error="Provider failed.",
    )

    result = ai_judge.judge(
        response,
        task_type="knowledge",
    )

    assert result.score == 0.0
    assert result.verified is False
    assert "Provider failed." in result.reasoning


def test_ai_judge_does_not_accept_minimal_content_just_from_confidence():

    response = ProviderResponse(
        provider="test",
        model="test-model",
        text="yes",
        success=True,
        latency=1.0,
        confidence=1.0,
    )

    result = ai_judge.judge(
        response,
        task_type="knowledge",
    )

    assert result.verified is False


def test_ai_judge_rejects_one_word_response():

    response = ProviderResponse(
        provider="test",
        model="test-model",
        text="yes",
        success=True,
        latency=1.0,
        confidence=1.0,
    )

    result = ai_judge.judge(
        response,
        task_type="knowledge",
    )

    assert result.verified is False
    assert "insufficient content" in result.reasoning


def test_ai_judge_accepts_multi_word_response():

    response = ProviderResponse(
        provider="test",
        model="test-model",
        text=(
            "Python is a programming language."
        ),
        success=True,
        latency=1.0,
        confidence=1.0,
    )

    result = ai_judge.judge(
        response,
        task_type="knowledge",
    )

    assert result.verified is True
