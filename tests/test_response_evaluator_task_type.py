from backend.app.providers.provider_response import (
    ProviderResponse,
)

from backend.app.providers.response_evaluator import (
    response_evaluator,
)


def make_response(
    text: str,
    latency: float = 2.0,
    confidence: float = 1.0,
):
    return ProviderResponse(
        provider="test",
        model="test-model",
        text=text,
        success=True,
        latency=latency,
        confidence=confidence,
    )


def test_task_type_is_optional():

    response = make_response(
        "Python is a programming language."
    )

    result = response_evaluator.evaluate(
        response,
    )

    assert 0.0 <= result.score <= 1.0


def test_chat_evaluation_works():

    response = make_response(
        "Hello! How can I help you today?"
    )

    result = response_evaluator.evaluate(
        response,
        task_type="chat",
    )

    assert 0.0 <= result.score <= 1.0


def test_code_evaluation_works():

    response = make_response(
        "def add(a, b):\n"
        "    return a + b"
    )

    result = response_evaluator.evaluate(
        response,
        task_type="code",
    )

    assert 0.0 <= result.score <= 1.0


def test_knowledge_evaluation_works():

    response = make_response(
        "Python is a high-level programming language "
        "used for software development, automation, "
        "data analysis, and artificial intelligence."
    )

    result = response_evaluator.evaluate(
        response,
        task_type="knowledge",
    )

    assert 0.0 <= result.score <= 1.0


def test_unknown_task_type_falls_back_safely():

    response = make_response(
        "A normal response."
    )

    result = response_evaluator.evaluate(
        response,
        task_type="unknown_task",
    )

    assert 0.0 <= result.score <= 1.0


def test_evaluate_all_accepts_task_type():

    responses = [
        make_response(
            "Answer A.",
            latency=2.0,
        ),
        make_response(
            "Answer B.",
            latency=3.0,
        ),
    ]

    results = response_evaluator.evaluate_all(
        responses,
        task_type="reasoning",
    )

    assert len(results) == 2

    for result in results:
        assert 0.0 <= result.score <= 1.0
