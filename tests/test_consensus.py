
from backend.app.providers.consensus_engine import consensus_engine
from backend.app.providers.provider_response import ProviderResponse


def test_consensus_passes_task_type_to_judge():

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

    result = consensus_engine.build(
        [response],
        task_type="code",
    )

    assert result.evaluations
    assert result.evaluations[0].provider == "test"

    assert result.judge_results
    assert result.judge_results[0].provider == "test"

    assert (
        "code"
        in result.judge_results[0].reasoning
    )
