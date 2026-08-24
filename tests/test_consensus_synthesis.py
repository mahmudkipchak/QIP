import importlib

from backend.app.providers.provider_response import ProviderResponse
from backend.app.providers.evaluation_result import EvaluationResult
from backend.app.providers.judge_result import JudgeResult
from backend.app.providers.consensus_engine import consensus_engine


def make_response(provider, text):
    return ProviderResponse(
        provider=provider,
        model="test-model",
        text=text,
        success=True,
        latency=1.0,
        confidence=1.0,
    )


def test_consensus_uses_synthesis_engine(monkeypatch):

    responses = [
        make_response(
            "good",
            "Python is a programming language.",
        ),
        make_response(
            "second",
            "Python is widely used for software development.",
        ),
    ]

    consensus_module = importlib.import_module(
        "backend.app.providers.consensus_engine"
    )

    monkeypatch.setattr(
        consensus_module.response_evaluator,
        "evaluate_all",
        lambda responses, task_type=None: [
            EvaluationResult(
                provider="good",
                score=0.90,
                confidence=1.0,
                factuality=1.0,
                completeness=0.8,
                consistency=1.0,
                latency_score=1.0,
                reasoning="test",
            ),
            EvaluationResult(
                provider="second",
                score=0.70,
                confidence=1.0,
                factuality=1.0,
                completeness=0.5,
                consistency=1.0,
                latency_score=1.0,
                reasoning="test",
            ),
        ],
    )

    monkeypatch.setattr(
        consensus_module.ai_judge,
        "judge_all",
        lambda responses, task_type=None: [
            JudgeResult(
                provider="good",
                score=0.90,
                factuality=1.0,
                completeness=0.8,
                consistency=1.0,
                relevance=1.0,
                reasoning="verified",
                verified=True,
            ),
            JudgeResult(
                provider="second",
                score=0.70,
                factuality=1.0,
                completeness=0.5,
                consistency=1.0,
                relevance=1.0,
                reasoning="verified",
                verified=True,
            ),
        ],
    )

    def fake_synthesize(
        responses,
        synthesizer,
    ):
        assert len(responses) == 2
        assert synthesizer == "good"

        return ProviderResponse(
            provider="good",
            model="synthesis-model",
            text=(
                "Python is a programming language "
                "widely used for software development."
            ),
            success=True,
            latency=0.2,
            confidence=0.95,
        )

    monkeypatch.setattr(
        consensus_module.synthesis_engine,
        "synthesize",
        fake_synthesize,
    )

    result = consensus_engine.build(
        responses,
        task_type="knowledge",
    )

    assert result.winner == "good"

    assert result.answer == (
        "Python is a programming language "
        "widely used for software development."
    )


def test_consensus_falls_back_to_winner_when_synthesis_fails(monkeypatch):
    responses = [
        make_response(
            "good",
            "Python is a programming language.",
        ),
        make_response(
            "second",
            "Python is widely used for software development.",
        ),
    ]

    consensus_module = importlib.import_module(
        "backend.app.providers.consensus_engine"
    )

    monkeypatch.setattr(
        consensus_module.response_evaluator,
        "evaluate_all",
        lambda responses, task_type=None: [
            EvaluationResult(
                provider="good",
                score=0.90,
                confidence=1.0,
                factuality=1.0,
                completeness=0.8,
                consistency=1.0,
                latency_score=1.0,
                reasoning="test",
            ),
            EvaluationResult(
                provider="second",
                score=0.70,
                confidence=1.0,
                factuality=1.0,
                completeness=0.5,
                consistency=1.0,
                latency_score=1.0,
                reasoning="test",
            ),
        ],
    )

    monkeypatch.setattr(
        consensus_module.ai_judge,
        "judge_all",
        lambda responses, task_type=None: [
            JudgeResult(
                provider="good",
                score=0.90,
                factuality=1.0,
                completeness=0.8,
                consistency=1.0,
                relevance=1.0,
                reasoning="verified",
                verified=True,
            ),
            JudgeResult(
                provider="second",
                score=0.70,
                factuality=1.0,
                completeness=0.5,
                consistency=1.0,
                relevance=1.0,
                reasoning="verified",
                verified=True,
            ),
        ],
    )

    def failing_synthesize(responses, synthesizer):
        raise RuntimeError("Synthesis provider failed")

    monkeypatch.setattr(
        consensus_module.synthesis_engine,
        "synthesize",
        failing_synthesize,
    )

    result = consensus_engine.build(
        responses,
        task_type="knowledge",
    )

    assert result.winner == "good"
    assert result.answer == "Python is a programming language."
