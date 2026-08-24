import pytest
import json
from backend.app.intelligence.world_research_engine import (
    WorldResearchEngine,
    ResearchSubject,
    ResearchMeasurement,
    ResearchResult,
    ResearchDecision,
    ResearchEvidence,
    ResearchCostProfile,
    ResearchRiskProfile,
)


def test_decision_without_measurements():
    engine = WorldResearchEngine()

    result = engine.decide(
        ResearchSubject(name="test"),
        [],
    )

    assert result.action == "TEST_MORE"
    assert result.confidence == 0.0


def test_decision_reject():
    engine = WorldResearchEngine()

    result = engine.decide(
        ResearchSubject(name="test"),
        [ResearchMeasurement("quality", 0.40)],
    )

    assert result.action == "REJECT"


def test_decision_monitor():
    engine = WorldResearchEngine()

    result = engine.decide(
        ResearchSubject(name="test"),
        [ResearchMeasurement("quality", 0.70)],
    )

    assert result.action == "MONITOR"


def test_decision_adopt():
    engine = WorldResearchEngine()

    result = engine.decide(
        ResearchSubject(name="test"),
        [ResearchMeasurement("quality", 0.90)],
    )

    assert result.action == "ADOPT"
from backend.app.intelligence.world_research_engine import (
    WorldResearchEngine,
    ResearchSubject,
    ResearchMeasurement,
    ResearchResult,
    ResearchDecision,
)


def test_comparison_reject():
    engine = WorldResearchEngine()

    result = engine.decide_comparison(
        ResearchSubject(name="test"),
        [ResearchMeasurement("comparison_difference", -0.10)],
    )

    assert result.action == "REJECT"


def test_comparison_monitor():
    engine = WorldResearchEngine()

    result = engine.decide_comparison(
        ResearchSubject(name="test"),
        [ResearchMeasurement("comparison_difference", 0.165)],
    )

    assert result.action == "MONITOR"


def test_comparison_adopt():
    engine = WorldResearchEngine()

    result = engine.decide_comparison(
        ResearchSubject(name="test"),
        [ResearchMeasurement("comparison_difference", 0.25)],
    )

    assert result.action == "ADOPT"
from backend.app.intelligence.world_research_engine import (
    WorldResearchEngine,
    ResearchMeasurement,
    ResearchResult,
    ResearchDecision,
    ResearchSubject,
)


def test_test_result_is_measured():
    engine = WorldResearchEngine()

    measurements = engine.test(
        ResearchSubject(
            name="working-test",
            test_command="python -c \"print(123)\"",
        ),
        [],
    )

    assert len(measurements) == 1
    assert measurements[0].metric == "test_success"
    assert measurements[0].value == 1.0

    measured = engine.measure(measurements)

    assert measured == 1.0


def test_failed_test_is_measured():
    engine = WorldResearchEngine()

    measurements = engine.test(
        ResearchSubject(
            name="failing-test",
            test_command="python -c \"raise SystemExit(1)\"",
        ),
        [],
    )

    assert len(measurements) == 1
    assert measurements[0].metric == "test_success"
    assert measurements[0].value == 0.0

    measured = engine.measure(measurements)

    assert measured == 0.0
from backend.app.intelligence.world_research_engine import (
    WorldResearchEngine,
    ResearchMeasurement,
    ResearchResult,
    ResearchDecision,
    ResearchSubject,
)


def test_failed_validation_blocks_adoption():
    engine = WorldResearchEngine()

    decision = engine.decide_comparison(
        ResearchSubject(name="external-model"),
        [
            ResearchMeasurement(
                metric="comparison_difference",
                value=0.50,
            ),
            ResearchMeasurement(
                metric="test_success",
                value=0.0,
            ),
        ],
    )

    assert decision.action == "REJECT"
    assert decision.confidence == 0.0
from backend.app.intelligence.world_research_engine import (
    WorldResearchEngine,
    ResearchSubject,
)


def test_discover_web_then_understand(
    monkeypatch,
):

    engine = WorldResearchEngine()

    class FakeWebTool:

        def execute(
            self,
            context,
            url,
            method="GET",
            **kwargs,
        ):

            class Result:
                success = True
                output = {
                    "status_code": 200,
                    "text": "External model supports reasoning.",
                    "headers": {},
                }

            return Result()

    monkeypatch.setattr(
        "backend.app.intelligence.world_research_engine.web_tool",
        FakeWebTool(),
    )

    subject = ResearchSubject(
        name="reasoning-model",
    )

    discovered = engine.discover_web(
        subject,
        "https://example.com/model",
    )

    understood = engine.understand(
        subject,
        [discovered],
    )

    assert len(understood) == 1
    assert understood[0].source == "https://example.com/model"
    assert understood[0].claim == "reasoning-model"
    assert understood[0].evidence == [
        "External model supports reasoning."
    ]
    assert understood[0].confidence == 1.0
from backend.app.intelligence.world_research_engine import (
    WorldResearchEngine,
    ResearchSubject,
    ResearchEvidence,
    ResearchCostProfile,
    ResearchRiskProfile,
)


def test_compare_uses_explicit_external_metric():

    engine = WorldResearchEngine()

    subject = ResearchSubject(
        name="reasoning-model",
    )

    evidence = [
        ResearchEvidence(
            source="benchmark",
            claim="reasoning quality",
            evidence=["benchmark score"],
            confidence=1.0,
            metrics={
                "quality": 0.90,
            },
        )
    ]

    comparisons = engine.compare(
        subject,
        evidence,
    )

    assert len(comparisons) == 1
    assert comparisons[0].subject == "reasoning-model"
    assert comparisons[0].qip_value == 0.735
    assert comparisons[0].external_value == 0.90
from backend.app.intelligence.world_research_engine import (
    WorldResearchEngine,
    ResearchSubject,
    ResearchEvidence,
    ResearchCostProfile,
    ResearchRiskProfile,
)


def test_full_research_pipeline(
    monkeypatch,
):

    engine = WorldResearchEngine()

    class FakeWebTool:

        def execute(
            self,
            context,
            url,
            method="GET",
            **kwargs,
        ):

            class Result:
                success = True
                output = {
                    "status_code": 200,
                    "text": "External reasoning model benchmark.",
                    "headers": {},
                }

            return Result()

    monkeypatch.setattr(
        "backend.app.intelligence.world_research_engine.web_tool",
        FakeWebTool(),
    )

    subject = ResearchSubject(
        name="external-reasoning-model",
        test_command="python -c \"print(123)\"",
    )

    discovered = engine.discover_web(
        subject,
        "https://example.com/model",
    )

    discovered.metrics = {
        "quality": 0.90,
    }

    result = engine.research(
        subject,
        [discovered],
    )

    assert result.subject.name == "external-reasoning-model"
    assert len(result.evidence) == 1
    assert len(result.comparisons) == 1
    assert result.comparisons[0].qip_value == 0.735
    assert result.comparisons[0].external_value == 0.90
    assert len(result.measurements) == 2

    assert result.measurements[0].metric == "comparison_difference"
    assert abs(
        result.measurements[0].value - 0.165
    ) < 1e-9

    assert result.measurements[1].metric == "test_success"
    assert result.measurements[1].value == 1.0
    assert result.decision is not None
    assert result.decision.action == "MONITOR"
from backend.app.intelligence.world_research_engine import (
    WorldResearchEngine,
    ResearchSubject,
    ResearchEvidence,
    ResearchCostProfile,
    ResearchRiskProfile,
)


def _run_research(
    monkeypatch,
    external_quality: float,
    test_success: bool = True,
):

    engine = WorldResearchEngine()

    class FakeWebTool:

        def execute(
            self,
            context,
            url,
            method="GET",
            **kwargs,
        ):

            class Result:
                success = True
                output = {
                    "status_code": 200,
                    "text": "External benchmark.",
                    "headers": {},
                }

            return Result()

    monkeypatch.setattr(
        "backend.app.intelligence.world_research_engine.web_tool",
        FakeWebTool(),
    )

    command = (
        'python -c "print(123)"'
        if test_success
        else 'python -c "raise SystemExit(1)"'
    )

    subject = ResearchSubject(
        name="external-model",
        test_command=command,
    )

    evidence = ResearchEvidence(
        source="benchmark",
        claim="quality",
        evidence=["benchmark score"],
        confidence=1.0,
        metrics={
            "quality": external_quality,
        },
    )

    discovered = engine.discover(
        subject,
    )

    understood = engine.understand(
        subject,
        [evidence],
    )

    comparisons = engine.compare(
        subject,
        understood,
    )

    measurements = engine.test(
        subject,
        comparisons,
    )

    decision = engine.decide_comparison(
        subject,
        measurements,
    )

    return decision


def test_full_research_reject(
    monkeypatch,
):

    decision = _run_research(
        monkeypatch,
        external_quality=0.70,
    )

    assert decision.action == "REJECT"


def test_full_research_monitor(
    monkeypatch,
):

    decision = _run_research(
        monkeypatch,
        external_quality=0.90,
    )

    assert decision.action == "MONITOR"


def test_full_research_adopt(
    monkeypatch,
):

    decision = _run_research(
        monkeypatch,
        external_quality=1.00,
    )

    assert decision.action == "ADOPT"
from backend.app.intelligence.world_research_engine import (
    WorldResearchEngine,
    ResearchSubject,
)


def test_research_auto_discovers_from_source(
    monkeypatch,
):

    engine = WorldResearchEngine()

    class FakeWebTool:

        def execute(
            self,
            context,
            url,
            method="GET",
            **kwargs,
        ):

            class Result:
                success = True
                output = {
                    "status_code": 200,
                    "text": "External reasoning model.",
                    "headers": {},
                }

            return Result()

    monkeypatch.setattr(
        "backend.app.intelligence.world_research_engine.web_tool",
        FakeWebTool(),
    )

    subject = ResearchSubject(
        name="external-model",
        source="https://example.com/model",
        test_command="python -c \"print(123)\"",
    )

    result = engine.research(
        subject,
    )

    assert len(result.evidence) == 1
    assert result.evidence[0].source == (
        "https://example.com/model"
    )
    assert result.evidence[0].claim == "external-model"
    assert len(result.measurements) == 1
    assert result.measurements[0].metric == "test_success"
    assert result.measurements[0].value == 1.0
from backend.app.intelligence.world_research_engine import (
    WorldResearchEngine,
    ResearchSubject,
)
from backend.app.memory.world_research_memory import (
    world_research_memory,
)

def test_research_cost_profile_contract():

    engine = WorldResearchEngine()

    profile = engine.build_cost_profile(
        latency=0.20,
        compute=0.30,
        memory=0.10,
        integration=0.40,
        risk=0.20,
    )

    assert profile.latency == 0.20
    assert profile.compute == 0.30
    assert profile.memory == 0.10
    assert profile.integration == 0.40
    assert profile.risk == 0.20


def test_research_persists_result(
    monkeypatch,
):

    engine = WorldResearchEngine()

    class FakeWebTool:

        def execute(
            self,
            context,
            url,
            method="GET",
            **kwargs,
        ):

            class Result:
                success = True
                output = {
                    "status_code": 200,
                    "text": "External model benchmark.",
                    "headers": {},
                }

            return Result()

    monkeypatch.setattr(
        "backend.app.intelligence.world_research_engine.web_tool",
        FakeWebTool(),
    )

    subject = ResearchSubject(
        name="persistent-research-test",
        source="https://example.com/model",
        test_command='python -c "print(123)"',
    )

    result = engine.research(subject)

    assert result.decision is not None

    records = world_research_memory.list(
        subject="persistent-research-test",
    )

    assert len(records) >= 1

    record = records[0]

    assert record.subject == "persistent-research-test"
    assert record.source == "https://example.com/model"
    assert record.decision == result.decision.action
    assert record.confidence == result.decision.confidence

    assert world_research_memory.delete(
        record.id,
    ) is True
from backend.app.intelligence.world_research_engine import (
    WorldResearchEngine,
    ResearchSubject,
)
from backend.app.memory.world_research_memory import (
    world_research_memory,
)


def test_research_returns_previous_result():

    first = world_research_memory.create(
        subject="previous-result-test",
        decision="REJECT",
        confidence=0.10,
    )

    engine = WorldResearchEngine()

    subject = ResearchSubject(
        name="previous-result-test",
    )

    result = engine.research(
        subject,
        evidence=[],
    )

    assert result.previous is not None
    assert result.previous.id == first.id
    assert result.previous.subject == "previous-result-test"
    assert result.previous.decision == "REJECT"
    assert result.previous.confidence == 0.10

    records = world_research_memory.list(
        subject="previous-result-test",
    )

    for record in records:
        world_research_memory.delete(record.id)
from backend.app.intelligence.world_research_engine import (
    WorldResearchEngine,
    ResearchSubject,
)
from backend.app.memory.world_research_memory import (
    world_research_memory,
)



def test_research_detects_decision_change():

    world_research_memory.create(
        subject="decision-change-test",
        decision="REJECT",
        confidence=0.10,
    )

    engine = WorldResearchEngine()

    result = engine.research(
        ResearchSubject(
            name="decision-change-test",
        ),
        evidence=[],
    )

    assert result.previous_decision == "REJECT"
    assert result.decision_changed is True

    for record in world_research_memory.list(
        subject="decision-change-test",
    ):
        world_research_memory.delete(record.id)


def test_research_detects_stable_decision():

    world_research_memory.create(
        subject="stable-decision-test",
        decision="MONITOR",
        confidence=0.165,
    )

    engine = WorldResearchEngine()

    result = engine.research(
        ResearchSubject(
            name="stable-decision-test",
            test_command='python -c "print(123)"',
        ),
        evidence=[
            ResearchEvidence(
                source="test",
                claim="quality",
                evidence=["benchmark"],
                confidence=1.0,
                metrics={
                    "quality": 0.90,
                },
            )
        ],
    )

    assert result.previous_decision == "MONITOR"
    assert result.decision_changed is False

    for record in world_research_memory.list(
        subject="stable-decision-test",
    ):
        world_research_memory.delete(record.id)


def test_adoption_score_accounts_for_cost():

    engine = WorldResearchEngine()

    profile = engine.build_cost_profile(
        latency=0.20,
        compute=0.20,
        memory=0.10,
        integration=0.10,
        risk=0.10,
    )

    score = engine.calculate_adoption_score(
        quality_advantage=0.30,
        cost_profile=profile,
    )

    assert score < 0.30
    assert score > 0.0


def test_adoption_score_zero_cost():

    engine = WorldResearchEngine()

    profile = engine.build_cost_profile()

    score = engine.calculate_adoption_score(
        quality_advantage=0.30,
        cost_profile=profile,
    )

    assert score == 0.30


def test_adoption_score_high_cost():

    engine = WorldResearchEngine()

    profile = engine.build_cost_profile(
        latency=1.0,
        compute=1.0,
        memory=1.0,
        integration=1.0,
        risk=1.0,
    )

    score = engine.calculate_adoption_score(
        quality_advantage=0.30,
        cost_profile=profile,
    )

    assert score < 0.0


def test_cost_can_block_adoption():

    engine = WorldResearchEngine()

    measurements = [
        ResearchMeasurement(
            metric="comparison_difference",
            value=0.30,
        ),
    ]

    profile = engine.build_cost_profile(
        latency=1.0,
        compute=1.0,
        memory=1.0,
        integration=1.0,
        risk=1.0,
    )

    decision = engine.decide_comparison(
        ResearchSubject(name="expensive-model"),
        measurements,
        cost_profile=profile,
    )

    assert decision.action == "REJECT"


def test_cost_can_reduce_adoption_to_monitor():

    engine = WorldResearchEngine()

    measurements = [
        ResearchMeasurement(
            metric="comparison_difference",
            value=0.25,
        ),
    ]

    profile = engine.build_cost_profile(
        latency=0.10,
        compute=0.10,
        memory=0.05,
        integration=0.10,
        risk=0.05,
    )

    decision = engine.decide_comparison(
        ResearchSubject(name="moderate-cost-model"),
        measurements,
        cost_profile=profile,
    )

    assert decision.action == "MONITOR"
    assert 0.0 < decision.confidence < 0.20


def test_low_cost_preserves_adoption():

    engine = WorldResearchEngine()

    measurements = [
        ResearchMeasurement(
            metric="comparison_difference",
            value=0.30,
        ),
    ]

    profile = engine.build_cost_profile(
        latency=0.01,
        compute=0.01,
        memory=0.01,
        integration=0.01,
        risk=0.01,
    )

    decision = engine.decide_comparison(
        ResearchSubject(name="efficient-model"),
        measurements,
        cost_profile=profile,
    )

    assert decision.action == "ADOPT"
    assert decision.confidence >= 0.20


def test_research_pipeline_uses_cost_profile():

    engine = WorldResearchEngine()

    profile = engine.build_cost_profile(
        latency=0.50,
        compute=0.50,
        memory=0.50,
        integration=0.50,
        risk=0.50,
    )

    subject = ResearchSubject(
        name="cost-aware-model",
        test_command='python -c "print(123)"',
        cost_profile=profile,
    )

    evidence = [
        ResearchEvidence(
            source="benchmark",
            claim="quality",
            evidence=["benchmark"],
            confidence=1.0,
            metrics={
                "quality": 0.90,
            },
        )
    ]

    result = engine.research(
        subject,
        evidence,
    )

    assert result.decision is not None
    assert result.decision.action == "REJECT"


def test_research_result_contains_cost_profile():

    engine = WorldResearchEngine()

    profile = engine.build_cost_profile(
        latency=0.20,
        compute=0.30,
        memory=0.10,
        integration=0.40,
        risk=0.20,
    )

    subject = ResearchSubject(
        name="result-cost-test",
        test_command='python -c "print(123)"',
        cost_profile=profile,
    )

    result = engine.research(
        subject,
        evidence=[],
    )

    assert result.cost_profile is profile
    assert result.cost_profile.integration == 0.40
    assert result.cost_profile.risk == 0.20


def test_research_persists_cost_profile_end_to_end():

    import json
    from backend.app.memory.world_research_memory import (
        world_research_memory,
    )

    engine = WorldResearchEngine()

    profile = engine.build_cost_profile(
        latency=0.20,
        compute=0.30,
        memory=0.10,
        integration=0.40,
        risk=0.20,
    )

    subject = ResearchSubject(
        name="e2e-cost-persistence-test",
        cost_profile=profile,
    )

    result = engine.research(
        subject,
        evidence=[],
    )

    assert result.cost_profile is profile

    stored = world_research_memory.latest(
        "e2e-cost-persistence-test",
    )

    assert stored is not None

    stored_profile = json.loads(
        stored.cost_profile
    )

    assert stored_profile["latency"] == 0.20
    assert stored_profile["compute"] == 0.30
    assert stored_profile["memory"] == 0.10
    assert stored_profile["integration"] == 0.40
    assert stored_profile["risk"] == 0.20


def test_operational_risk_profile_contract():

    engine = WorldResearchEngine()

    profile = engine.build_risk_profile(
        reliability=0.20,
        security=0.10,
        dependency=0.30,
        failure_impact=0.40,
    )

    assert profile.reliability == 0.20
    assert profile.security == 0.10
    assert profile.dependency == 0.30
    assert profile.failure_impact == 0.40


def test_operational_risk_score():

    engine = WorldResearchEngine()

    profile = engine.build_risk_profile(
        reliability=0.20,
        security=0.10,
        dependency=0.30,
        failure_impact=0.40,
    )

    score = engine.calculate_risk_score(
        profile,
    )

    assert score == 0.28



def test_operational_risk_score_zero():

    engine = WorldResearchEngine()

    profile = engine.build_risk_profile()

    score = engine.calculate_risk_score(profile)

    assert score == 0.0


def test_operational_risk_score_maximum():

    engine = WorldResearchEngine()

    profile = engine.build_risk_profile(
        reliability=1.0,
        security=1.0,
        dependency=1.0,
        failure_impact=1.0,
    )

    score = engine.calculate_risk_score(profile)

    assert score == 1.0


def test_high_operational_risk_blocks_adoption():

    engine = WorldResearchEngine()

    measurements = [
        ResearchMeasurement(
            metric="comparison_difference",
            value=0.80,
        ),
    ]

    risk_profile = engine.build_risk_profile(
        reliability=1.0,
        security=1.0,
        dependency=1.0,
        failure_impact=1.0,
    )

    decision = engine.decide_comparison(
        ResearchSubject(name="high-risk-model"),
        measurements,
        risk_profile=risk_profile,
    )

    assert decision.action == "REJECT"


def test_research_pipeline_uses_risk_profile():

    engine = WorldResearchEngine()

    risk_profile = engine.build_risk_profile(
        reliability=1.0,
        security=1.0,
        dependency=1.0,
        failure_impact=1.0,
    )

    subject = ResearchSubject(
        name="pipeline-risk-test",
        risk_profile=risk_profile,
    )

    result = engine.research(
        subject,
        evidence=[
            ResearchEvidence(
                source="benchmark",
                claim="quality",
                evidence=["benchmark"],
                confidence=1.0,
                metrics={
                    "quality": 0.95,
                },
            )
        ],
    )

    assert result.decision is not None
    assert result.decision.action == "REJECT"


def test_medium_operational_risk_forces_monitor():

    engine = WorldResearchEngine()

    measurements = [
        ResearchMeasurement(
            metric="comparison_difference",
            value=0.80,
        ),
    ]

    risk_profile = engine.build_risk_profile(
        reliability=0.50,
        security=0.50,
        dependency=0.50,
        failure_impact=0.75,
    )

    decision = engine.decide_comparison(
        ResearchSubject(name="medium-risk-model"),
        measurements,
        risk_profile=risk_profile,
    )

    assert decision.action == "MONITOR"


def test_low_operational_risk_allows_adoption():

    engine = WorldResearchEngine()

    measurements = [
        ResearchMeasurement(
            metric="comparison_difference",
            value=0.80,
        ),
    ]

    risk_profile = engine.build_risk_profile(
        reliability=0.10,
        security=0.10,
        dependency=0.10,
        failure_impact=0.10,
    )

    decision = engine.decide_comparison(
        ResearchSubject(name="low-risk-model"),
        measurements,
        risk_profile=risk_profile,
    )

    assert decision.action == "ADOPT"


def test_research_result_contains_risk_profile():

    engine = WorldResearchEngine()

    risk_profile = engine.build_risk_profile(
        reliability=0.10,
        security=0.20,
        dependency=0.30,
        failure_impact=0.40,
    )

    subject = ResearchSubject(
        name="result-risk-test",
        risk_profile=risk_profile,
    )

    result = engine.research(
        subject,
        evidence=[
            ResearchEvidence(
                source="benchmark",
                claim="quality",
                evidence=["benchmark"],
                confidence=1.0,
                metrics={
                    "quality": 0.90,
                },
            )
        ],
    )

    assert result.risk_profile is risk_profile
    assert result.risk_profile.security == 0.20
    assert result.risk_profile.failure_impact == 0.40
from backend.app.memory.world_research_memory import world_research_memory


def test_research_persists_risk_profile_end_to_end():

    engine = WorldResearchEngine()

    risk_profile = engine.build_risk_profile(
        reliability=0.10,
        security=0.20,
        dependency=0.30,
        failure_impact=0.40,
    )

    subject = ResearchSubject(
        name="e2e-risk-persistence-test",
        risk_profile=risk_profile,
    )

    result = engine.research(
        subject,
        evidence=[
            ResearchEvidence(
                source="benchmark",
                claim="quality",
                evidence=["benchmark"],
                confidence=1.0,
                metrics={
                    "quality": 0.90,
                },
            )
        ],
    )

    assert result.risk_profile is risk_profile

    stored = world_research_memory.latest(
        "e2e-risk-persistence-test",
    )

    assert stored is not None
    assert stored.risk_profile is not None

def test_detect_research_change_contract():

    engine = WorldResearchEngine()

    previous = ResearchResult(
        subject=ResearchSubject(
            name="change-test-model",
        ),
        decision=ResearchDecision(
            action="MONITOR",
            reason="Previous evaluation.",
            confidence=0.50,
        ),
    )

    current = ResearchResult(
        subject=ResearchSubject(
            name="change-test-model",
        ),
        decision=ResearchDecision(
            action="ADOPT",
            reason="Current evaluation.",
            confidence=0.80,
        ),
    )

    change = engine.detect_research_change(
        previous,
        current,
    )

    assert change.changed is True
    assert change.previous_decision == "MONITOR"
    assert change.current_decision == "ADOPT"
    assert change.confidence_delta == 0.30
    assert change.reason != ""


def test_detect_research_change_returns_stable_for_identical_results():

    engine = WorldResearchEngine()

    previous = ResearchResult(
        subject=ResearchSubject(
            name="stable-change-test",
        ),
        decision=ResearchDecision(
            action="MONITOR",
            reason="Same evaluation.",
            confidence=0.50,
        ),
    )

    current = ResearchResult(
        subject=ResearchSubject(
            name="stable-change-test",
        ),
        decision=ResearchDecision(
            action="MONITOR",
            reason="Same evaluation.",
            confidence=0.50,
        ),
    )

    change = engine.detect_research_change(
        previous,
        current,
    )

    assert change.changed is False
    assert change.previous_decision == "MONITOR"
    assert change.current_decision == "MONITOR"
    assert change.confidence_delta == 0.0
    assert change.reason == "No meaningful research change detected."

def test_detect_research_change_detects_confidence_change():

    engine = WorldResearchEngine()

    previous = ResearchResult(
        subject=ResearchSubject(
            name="confidence-change-test",
        ),
        decision=ResearchDecision(
            action="MONITOR",
            reason="Previous evaluation.",
            confidence=0.50,
        ),
    )

    current = ResearchResult(
        subject=ResearchSubject(
            name="confidence-change-test",
        ),
        decision=ResearchDecision(
            action="MONITOR",
            reason="Updated evaluation.",
            confidence=0.70,
        ),
    )

    change = engine.detect_research_change(
        previous,
        current,
    )

    assert change.changed is True
    assert change.previous_decision == "MONITOR"
    assert change.current_decision == "MONITOR"
    assert change.confidence_delta == 0.20
    assert change.reason == "Research confidence changed."

def test_detect_research_change_detects_measurement_change():

    engine = WorldResearchEngine()

    previous = ResearchResult(
        subject=ResearchSubject(
            name="measurement-change-test",
        ),
        measurements=[
            ResearchMeasurement(
                metric="comparison_difference",
                value=0.60,
            ),
        ],
    )

    current = ResearchResult(
        subject=ResearchSubject(
            name="measurement-change-test",
        ),
        measurements=[
            ResearchMeasurement(
                metric="comparison_difference",
                value=0.85,
            ),
        ],
    )

    change = engine.detect_research_change(
        previous,
        current,
    )

    assert change.changed is True
    assert change.reason == "Research measurements changed."

def test_detect_research_change_detects_cost_change():

    engine = WorldResearchEngine()

    previous = ResearchResult(
        subject=ResearchSubject(
            name="cost-change-test",
        ),
        cost_profile=engine.build_cost_profile(
            latency=0.20,
            compute=0.20,
            memory=0.20,
            integration=0.20,
            risk=0.20,
        ),
    )

    current = ResearchResult(
        subject=ResearchSubject(
            name="cost-change-test",
        ),
        cost_profile=engine.build_cost_profile(
            latency=0.70,
            compute=0.20,
            memory=0.20,
            integration=0.20,
            risk=0.20,
        ),
    )

    change = engine.detect_research_change(
        previous,
        current,
    )

    assert change.changed is True
    assert change.reason == "Research cost changed."
    assert change.cost_delta["latency"] == 0.50

def test_detect_research_change_detects_risk_change():

    engine = WorldResearchEngine()

    previous = ResearchResult(
        subject=ResearchSubject(name="risk-change-test"),
        risk_profile=engine.build_risk_profile(
            reliability=0.20,
            security=0.20,
            dependency=0.20,
            failure_impact=0.20,
        ),
    )

    current = ResearchResult(
        subject=ResearchSubject(name="risk-change-test"),
        risk_profile=engine.build_risk_profile(
            reliability=0.70,
            security=0.20,
            dependency=0.20,
            failure_impact=0.20,
        ),
    )

    change = engine.detect_research_change(
        previous,
        current,
    )

    assert change.changed is True
    assert change.reason == "Research risk changed."
    assert change.risk_delta["reliability"] == 0.50

def test_research_change_detects_significant_quality_improvement():

    engine = WorldResearchEngine()

    previous = ResearchResult(
        subject=ResearchSubject(name="significance-test"),
        measurements=[
            ResearchMeasurement(
                metric="comparison_difference",
                value=0.10,
            ),
        ],
    )

    current = ResearchResult(
        subject=ResearchSubject(name="significance-test"),
        measurements=[
            ResearchMeasurement(
                metric="comparison_difference",
                value=0.50,
            ),
        ],
    )

    change = engine.detect_research_change(
        previous,
        current,
    )

    assert change.changed is True
    assert change.significant is True

def test_research_change_detects_significant_quality_regression():

    engine = WorldResearchEngine()

    previous = ResearchResult(
        subject=ResearchSubject(name="regression-significance-test"),
        measurements=[
            ResearchMeasurement(
                metric="comparison_difference",
                value=0.80,
            ),
        ],
    )

    current = ResearchResult(
        subject=ResearchSubject(name="regression-significance-test"),
        measurements=[
            ResearchMeasurement(
                metric="comparison_difference",
                value=0.40,
            ),
        ],
    )

    change = engine.detect_research_change(
        previous,
        current,
    )

    assert change.changed is True
    assert change.significant is True

def test_research_change_detects_significant_cost_change():

    engine = WorldResearchEngine()

    previous = ResearchResult(
        subject=ResearchSubject(name="significant-cost-test"),
        cost_profile=engine.build_cost_profile(
            latency=0.10,
            compute=0.20,
            memory=0.20,
            integration=0.20,
            risk=0.20,
        ),
    )

    current = ResearchResult(
        subject=ResearchSubject(name="significant-cost-test"),
        cost_profile=engine.build_cost_profile(
            latency=0.50,
            compute=0.20,
            memory=0.20,
            integration=0.20,
            risk=0.20,
        ),
    )

    change = engine.detect_research_change(
        previous,
        current,
    )

    assert change.changed is True
    assert change.significant is True

def test_research_change_detects_significant_risk_change():

    engine = WorldResearchEngine()

    previous = ResearchResult(
        subject=ResearchSubject(name="significant-risk-test"),
        risk_profile=engine.build_risk_profile(
            reliability=0.10,
            security=0.20,
            dependency=0.20,
            failure_impact=0.20,
        ),
    )

    current = ResearchResult(
        subject=ResearchSubject(name="significant-risk-test"),
        risk_profile=engine.build_risk_profile(
            reliability=0.50,
            security=0.20,
            dependency=0.20,
            failure_impact=0.20,
        ),
    )

    change = engine.detect_research_change(
        previous,
        current,
    )

    assert change.changed is True
    assert change.significant is True

def test_research_change_significant_decision_change():

    engine = WorldResearchEngine()

    previous = ResearchResult(
        subject=ResearchSubject(name="significant-decision-test"),
        decision=ResearchDecision(
            action="MONITOR",
            reason="Previous.",
            confidence=0.50,
        ),
    )

    current = ResearchResult(
        subject=ResearchSubject(name="significant-decision-test"),
        decision=ResearchDecision(
            action="ADOPT",
            reason="Current.",
            confidence=0.80,
        ),
    )

    change = engine.detect_research_change(
        previous,
        current,
    )

    assert change.changed is True
    assert change.significant is True
    assert change.reason == "Research decision changed."

def test_research_change_requires_review_when_significant():

    engine = WorldResearchEngine()

    previous = ResearchResult(
        subject=ResearchSubject(name="review-test"),
        decision=ResearchDecision(
            action="ADOPT",
            reason="Previous.",
            confidence=0.85,
        ),
        measurements=[
            ResearchMeasurement(
                metric="comparison_difference",
                value=0.80,
            ),
        ],
    )

    current = ResearchResult(
        subject=ResearchSubject(name="review-test"),
        decision=ResearchDecision(
            action="ADOPT",
            reason="Current.",
            confidence=0.85,
        ),
        measurements=[
            ResearchMeasurement(
                metric="comparison_difference",
                value=0.40,
            ),
        ],
    )

    change = engine.detect_research_change(
        previous,
        current,
    )

    assert change.changed is True
    assert change.significant is True

def test_research_change_requires_re_evaluation():

    engine = WorldResearchEngine()

    previous = ResearchResult(
        subject=ResearchSubject(name="reevaluation-test"),
        decision=ResearchDecision(
            action="ADOPT",
            reason="Previous.",
            confidence=0.85,
        ),
        measurements=[
            ResearchMeasurement(
                metric="comparison_difference",
                value=0.80,
            ),
        ],
    )

    current = ResearchResult(
        subject=ResearchSubject(name="reevaluation-test"),
        decision=ResearchDecision(
            action="ADOPT",
            reason="Current.",
            confidence=0.85,
        ),
        measurements=[
            ResearchMeasurement(
                metric="comparison_difference",
                value=0.40,
            ),
        ],
    )

    change = engine.detect_research_change(
        previous,
        current,
    )

    assert change.changed is True
    assert change.significant is True
    assert change.requires_re_evaluation is True

def test_research_change_does_not_require_re_evaluation_when_insignificant():

    engine = WorldResearchEngine()

    previous = ResearchResult(
        subject=ResearchSubject(name="insignificant-review-test"),
        measurements=[
            ResearchMeasurement(
                metric="comparison_difference",
                value=0.40,
            ),
        ],
    )

    current = ResearchResult(
        subject=ResearchSubject(name="insignificant-review-test"),
        measurements=[
            ResearchMeasurement(
                metric="comparison_difference",
                value=0.50,
            ),
        ],
    )

    change = engine.detect_research_change(
        previous,
        current,
    )

    assert change.changed is True
    assert change.significant is False
    assert change.requires_re_evaluation is False

def test_research_change_reason_explains_re_evaluation():

    engine = WorldResearchEngine()

    previous = ResearchResult(
        subject=ResearchSubject(name="reevaluation-reason-test"),
        measurements=[
            ResearchMeasurement(
                metric="comparison_difference",
                value=0.80,
            ),
        ],
    )

    current = ResearchResult(
        subject=ResearchSubject(name="reevaluation-reason-test"),
        measurements=[
            ResearchMeasurement(
                metric="comparison_difference",
                value=0.40,
            ),
        ],
    )

    change = engine.detect_research_change(
        previous,
        current,
    )

    assert change.significant is True
    assert change.requires_re_evaluation is True
    assert "re-evaluation" in change.reason.lower()

def test_detect_research_change_detects_source_change():

    engine = WorldResearchEngine()

    previous = ResearchResult(
        subject=ResearchSubject(
            name="source-change-test",
            source="https://old.example.com",
        ),
    )

    current = ResearchResult(
        subject=ResearchSubject(
            name="source-change-test",
            source="https://new.example.com",
        ),
    )

    change = engine.detect_research_change(
        previous,
        current,
    )

    assert change.changed is True
    assert change.reason == "Research source changed."
    assert change.source_changed is True

def test_detect_research_change_detects_test_command_change():

    engine = WorldResearchEngine()

    previous = ResearchResult(
        subject=ResearchSubject(
            name="test-command-change",
            test_command="python old_test.py",
        ),
    )

    current = ResearchResult(
        subject=ResearchSubject(
            name="test-command-change",
            test_command="python new_test.py",
        ),
    )

    change = engine.detect_research_change(
        previous,
        current,
    )

    assert change.changed is True
    assert change.reason == "Research test command changed."
    assert change.test_command_changed is True

def test_source_change_requires_re_evaluation():

    engine = WorldResearchEngine()

    previous = ResearchResult(
        subject=ResearchSubject(
            name="source-reevaluation-test",
            source="https://old.example.com",
        ),
    )

    current = ResearchResult(
        subject=ResearchSubject(
            name="source-reevaluation-test",
            source="https://new.example.com",
        ),
    )

    change = engine.detect_research_change(
        previous,
        current,
    )

    assert change.changed is True
    assert change.source_changed is True
    assert change.requires_re_evaluation is True

def test_test_command_change_requires_re_evaluation():

    engine = WorldResearchEngine()

    previous = ResearchResult(
        subject=ResearchSubject(
            name="command-reevaluation-test",
            test_command="python old_test.py",
        ),
    )

    current = ResearchResult(
        subject=ResearchSubject(
            name="command-reevaluation-test",
            test_command="python new_test.py",
        ),
    )

    change = engine.detect_research_change(
        previous,
        current,
    )

    assert change.changed is True
    assert change.test_command_changed is True
    assert change.requires_re_evaluation is True

def test_research_memory_round_trip_preserves_risk_and_cost_profiles():

    subject_name = "memory-round-trip-test"

    engine = WorldResearchEngine()

    cost_profile = engine.build_cost_profile(
        latency=0.20,
        compute=0.30,
        memory=0.40,
        integration=0.10,
        risk=0.20,
    )

    risk_profile = engine.build_risk_profile(
        reliability=0.10,
        security=0.20,
        dependency=0.30,
        failure_impact=0.40,
    )

    record = world_research_memory.create(
        subject=subject_name,
        decision="MONITOR",
        confidence=0.70,
        cost_profile={
            "latency": cost_profile.latency,
            "compute": cost_profile.compute,
            "memory": cost_profile.memory,
            "integration": cost_profile.integration,
            "risk": cost_profile.risk,
        },
        risk_profile={
            "reliability": risk_profile.reliability,
            "security": risk_profile.security,
            "dependency": risk_profile.dependency,
            "failure_impact": risk_profile.failure_impact,
        },
    )

    loaded = world_research_memory.get(record.id)

    assert loaded is not None
    assert loaded.subject == subject_name
    assert loaded.decision == "MONITOR"
    assert loaded.confidence == 0.70
    assert '"latency": 0.2' in loaded.cost_profile
    assert '"reliability": 0.1' in loaded.risk_profile

def test_memory_previous_research_can_drive_change_detection():

    subject_name = "memory-previous-research-test"

    engine = WorldResearchEngine()

    previous_record = world_research_memory.create(
        subject=subject_name,
        decision="MONITOR",
        confidence=0.50,
        measurements=[
            {
                "metric": "comparison_difference",
                "value": 0.40,
            },
        ],
    )

    loaded = world_research_memory.get(previous_record.id)

    assert loaded is not None

    previous = ResearchResult(
        subject=ResearchSubject(
            name=loaded.subject,
        ),
        measurements=[
            ResearchMeasurement(
                metric=item["metric"],
                value=item["value"],
            )
            for item in json.loads(loaded.measurements)
        ],
        decision=ResearchDecision(
            action=loaded.decision,
            reason="Restored from research memory.",
            confidence=loaded.confidence,
        ),
    )

    current = ResearchResult(
        subject=ResearchSubject(
            name=subject_name,
        ),
        measurements=[
            ResearchMeasurement(
                metric="comparison_difference",
                value=0.80,
            ),
        ],
        decision=ResearchDecision(
            action="MONITOR",
            reason="Current evaluation.",
            confidence=0.50,
        ),
    )

    change = engine.detect_research_change(
        previous,
        current,
    )

    assert change.changed is True
    assert change.measurement_delta["comparison_difference"] == 0.40
    assert change.significant is True
    assert change.requires_re_evaluation is True


def test_latest_memory_research_can_be_used_as_previous():

    subject_name = "latest-previous-research-test"

    engine = WorldResearchEngine()

    first = world_research_memory.create(
        subject=subject_name,
        decision="MONITOR",
        confidence=0.50,
        measurements=[
            {
                "metric": "comparison_difference",
                "value": 0.30,
            },
        ],
    )

    second = world_research_memory.create(
        subject=subject_name,
        decision="MONITOR",
        confidence=0.60,
        measurements=[
            {
                "metric": "comparison_difference",
                "value": 0.50,
            },
        ],
    )

    latest = world_research_memory.latest(subject_name)

    assert latest is not None
    assert latest.id == second.id
    assert latest.id != first.id
    assert latest.subject == subject_name
    assert latest.decision == "MONITOR"
    assert latest.confidence == 0.60


def test_latest_restore_detect_change_requires_re_evaluation():

    subject_name = "latest-restore-change-test"

    engine = WorldResearchEngine()

    world_research_memory.create(
        subject=subject_name,
        decision="MONITOR",
        confidence=0.80,
        measurements=[
            {
                "metric": "comparison_difference",
                "value": 0.80,
            },
        ],
    )

    latest = world_research_memory.latest(subject_name)

    assert latest is not None

    previous = ResearchResult(
        subject=ResearchSubject(
            name=latest.subject,
        ),
        measurements=[
            ResearchMeasurement(
                metric=item["metric"],
                value=item["value"],
            )
            for item in json.loads(latest.measurements)
        ],
        decision=ResearchDecision(
            action=latest.decision,
            reason="Restored from latest research memory.",
            confidence=latest.confidence,
        ),
    )

    current = ResearchResult(
        subject=ResearchSubject(
            name=subject_name,
        ),
        measurements=[
            ResearchMeasurement(
                metric="comparison_difference",
                value=0.30,
            ),
        ],
        decision=ResearchDecision(
            action="MONITOR",
            reason="Current evaluation.",
            confidence=0.80,
        ),
    )

    change = engine.detect_research_change(
        previous,
        current,
    )

    assert change.changed is True
    assert change.measurement_delta["comparison_difference"] == -0.50
    assert change.significant is True
    assert change.requires_re_evaluation is True


def test_latest_restore_identical_result_is_stable():

    subject_name = "latest-restore-stable-test"

    engine = WorldResearchEngine()

    world_research_memory.create(
        subject=subject_name,
        decision="MONITOR",
        confidence=0.80,
        measurements=[
            {
                "metric": "comparison_difference",
                "value": 0.60,
            },
        ],
    )

    latest = world_research_memory.latest(subject_name)

    assert latest is not None

    previous = ResearchResult(
        subject=ResearchSubject(
            name=latest.subject,
        ),
        measurements=[
            ResearchMeasurement(
                metric=item["metric"],
                value=item["value"],
            )
            for item in json.loads(latest.measurements)
        ],
        decision=ResearchDecision(
            action=latest.decision,
            reason="Restored from latest research memory.",
            confidence=latest.confidence,
        ),
    )

    current = ResearchResult(
        subject=ResearchSubject(
            name=subject_name,
        ),
        measurements=[
            ResearchMeasurement(
                metric="comparison_difference",
                value=0.60,
            ),
        ],
        decision=ResearchDecision(
            action="MONITOR",
            reason="Same evaluation.",
            confidence=0.80,
        ),
    )

    change = engine.detect_research_change(
        previous,
        current,
    )

    assert change.changed is False
    assert change.significant is False
    assert change.requires_re_evaluation is False


def test_research_memory_lifecycle():

    subject_name = "research-memory-lifecycle-test"

    record = world_research_memory.create(
        subject=subject_name,
        decision="MONITOR",
        confidence=0.60,
    )

    assert record.id is not None

    loaded = world_research_memory.get(record.id)

    assert loaded is not None
    assert loaded.subject == subject_name

    latest = world_research_memory.latest(subject_name)

    assert latest is not None
    assert latest.id == record.id

    assert world_research_memory.delete(record.id) is True
    assert world_research_memory.get(record.id) is None
    assert world_research_memory.delete(record.id) is False


def test_research_memory_isolates_subjects():

    first = world_research_memory.create(
        subject="memory-isolation-A",
        decision="MONITOR",
        confidence=0.50,
    )

    second = world_research_memory.create(
        subject="memory-isolation-B",
        decision="ADOPT",
        confidence=0.90,
    )

    latest_a = world_research_memory.latest("memory-isolation-A")
    latest_b = world_research_memory.latest("memory-isolation-B")

    assert latest_a is not None
    assert latest_b is not None

    assert latest_a.id == first.id
    assert latest_b.id == second.id

    assert latest_a.subject == "memory-isolation-A"
    assert latest_b.subject == "memory-isolation-B"

    assert latest_a.decision == "MONITOR"
    assert latest_b.decision == "ADOPT"

    assert latest_a.confidence == 0.50
    assert latest_b.confidence == 0.90

    world_research_memory.delete(first.id)
    world_research_memory.delete(second.id)


def test_research_memory_list_filters_subject_and_limit():

    subject_name = "memory-list-filter-test"

    created_ids = []

    for index in range(3):
        record = world_research_memory.create(
            subject=subject_name,
            decision="MONITOR",
            confidence=0.50 + index * 0.10,
        )
        created_ids.append(record.id)

    world_research_memory.create(
        subject="memory-list-other-test",
        decision="ADOPT",
        confidence=0.90,
    )

    records = world_research_memory.list(
        subject=subject_name,
        limit=2,
    )

    assert len(records) == 2
    assert all(
        record.subject == subject_name
        for record in records
    )
    assert records[0].id == created_ids[2]
    assert records[1].id == created_ids[1]

    for record_id in created_ids:
        world_research_memory.delete(record_id)

    other = world_research_memory.latest(
        "memory-list-other-test"
    )

    if other is not None:
        world_research_memory.delete(other.id)


def test_research_memory_list_handles_empty_and_invalid_limit():

    subject_name = "memory-list-empty-test"

    assert world_research_memory.list(
        subject=subject_name,
        limit=0,
    ) == []

    assert world_research_memory.list(
        subject=subject_name,
        limit=-1,
    ) == []

    assert world_research_memory.list(
        subject=subject_name,
        limit=1,
    ) == []


def test_research_memory_preserves_full_research_payload():

    subject_name = "memory-full-payload-test"

    record = world_research_memory.create(
        subject=subject_name,
        source="https://example.com/research",
        decision="ADOPT",
        confidence=0.90,
        evidence=[
            {
                "source": "test-source",
                "claim": "validated claim",
            },
        ],
        comparisons=[
            {
                "metric": "quality",
                "current": 0.90,
                "candidate": 0.95,
            },
        ],
        measurements=[
            {
                "metric": "comparison_difference",
                "value": 0.50,
            },
        ],
        cost_profile={
            "latency": 0.20,
            "compute": 0.30,
            "memory": 0.40,
            "integration": 0.10,
            "risk": 0.20,
        },
        risk_profile={
            "reliability": 0.10,
            "security": 0.20,
            "dependency": 0.30,
            "failure_impact": 0.40,
        },
    )

    loaded = world_research_memory.get(record.id)

    assert loaded is not None
    assert loaded.source == "https://example.com/research"
    assert loaded.decision == "ADOPT"
    assert loaded.confidence == 0.90

    assert json.loads(loaded.evidence)[0]["claim"] == "validated claim"
    assert json.loads(loaded.comparisons)[0]["metric"] == "quality"
    assert json.loads(loaded.measurements)[0]["value"] == 0.50
    assert json.loads(loaded.cost_profile)["latency"] == 0.20
    assert json.loads(loaded.risk_profile)["security"] == 0.20

    world_research_memory.delete(record.id)


def test_research_memory_empty_payload_defaults():

    subject_name = "memory-empty-payload-test"

    record = world_research_memory.create(
        subject=subject_name,
    )

    loaded = world_research_memory.get(record.id)

    assert loaded is not None
    assert loaded.source is None
    assert loaded.decision is None
    assert loaded.confidence == 0.0

    assert json.loads(loaded.evidence) == []
    assert json.loads(loaded.comparisons) == []
    assert json.loads(loaded.measurements) == []
    assert json.loads(loaded.cost_profile) == {}
    assert json.loads(loaded.risk_profile) == {}

    world_research_memory.delete(record.id)


def test_research_memory_history_preserves_order():

    subject_name = "memory-history-order-test"

    first = world_research_memory.create(
        subject=subject_name,
        decision="MONITOR",
        confidence=0.40,
    )

    second = world_research_memory.create(
        subject=subject_name,
        decision="ADOPT",
        confidence=0.80,
    )

    third = world_research_memory.create(
        subject=subject_name,
        decision="REJECT",
        confidence=0.90,
    )

    history = world_research_memory.list(
        subject=subject_name,
        limit=10,
    )

    assert len(history) >= 3

    ids = [record.id for record in history[:3]]

    assert ids == [
        third.id,
        second.id,
        first.id,
    ]

    assert history[0].decision == "REJECT"
    assert history[1].decision == "ADOPT"
    assert history[2].decision == "MONITOR"

    world_research_memory.delete(first.id)
    world_research_memory.delete(second.id)
    world_research_memory.delete(third.id)


def test_latest_falls_back_to_previous_record_after_delete():

    subject_name = "latest-delete-fallback-test"

    first = world_research_memory.create(
        subject=subject_name,
        decision="MONITOR",
        confidence=0.40,
    )

    second = world_research_memory.create(
        subject=subject_name,
        decision="ADOPT",
        confidence=0.80,
    )

    latest = world_research_memory.latest(subject_name)

    assert latest is not None
    assert latest.id == second.id

    assert world_research_memory.delete(second.id) is True

    fallback = world_research_memory.latest(subject_name)

    assert fallback is not None
    assert fallback.id == first.id
    assert fallback.decision == "MONITOR"
    assert fallback.confidence == 0.40

    world_research_memory.delete(first.id)


def test_latest_ignores_other_subjects():

    subject_a = "latest-isolation-A"
    subject_b = "latest-isolation-B"

    first_a = world_research_memory.create(
        subject=subject_a,
        decision="MONITOR",
        confidence=0.40,
    )

    world_research_memory.create(
        subject=subject_b,
        decision="ADOPT",
        confidence=0.90,
    )

    second_a = world_research_memory.create(
        subject=subject_a,
        decision="ADOPT",
        confidence=0.80,
    )

    latest_a = world_research_memory.latest(subject_a)
    latest_b = world_research_memory.latest(subject_b)

    assert latest_a is not None
    assert latest_b is not None

    assert latest_a.id == second_a.id
    assert latest_a.id != first_a.id
    assert latest_a.subject == subject_a
    assert latest_a.decision == "ADOPT"

    assert latest_b.subject == subject_b
    assert latest_b.decision == "ADOPT"

    world_research_memory.delete(first_a.id)
    world_research_memory.delete(second_a.id)
    world_research_memory.delete(latest_b.id)


def test_latest_missing_returns_none():

    subject_name = "latest-missing-test"

    latest = world_research_memory.latest(subject_name)

    assert latest is None


def test_research_memory_get_missing_returns_none():

    missing_id = 999999999

    record = world_research_memory.get(missing_id)

    assert record is None


def test_research_memory_delete_missing_returns_false():

    missing_id = 999999998

    assert world_research_memory.delete(missing_id) is False


def test_research_memory_list_without_subject_returns_global_history():

    first = world_research_memory.create(
        subject="global-history-A",
        decision="MONITOR",
        confidence=0.40,
    )

    second = world_research_memory.create(
        subject="global-history-B",
        decision="ADOPT",
        confidence=0.80,
    )

    records = world_research_memory.list(limit=2)

    assert len(records) == 2
    assert records[0].id == second.id
    assert records[1].id == first.id

    world_research_memory.delete(first.id)
    world_research_memory.delete(second.id)


def test_research_memory_list_limit_one_returns_latest():

    subject_name = "memory-list-limit-one-test"

    first = world_research_memory.create(
        subject=subject_name,
        decision="MONITOR",
        confidence=0.40,
    )

    second = world_research_memory.create(
        subject=subject_name,
        decision="ADOPT",
        confidence=0.80,
    )

    records = world_research_memory.list(
        subject=subject_name,
        limit=1,
    )

    assert len(records) == 1
    assert records[0].id == second.id
    assert records[0].id != first.id

    world_research_memory.delete(first.id)
    world_research_memory.delete(second.id)


def test_research_memory_preserves_source_and_command_history():

    subject_name = "memory-source-command-history-test"

    first = world_research_memory.create(
        subject=subject_name,
        source="https://old.example.com",
        decision="MONITOR",
        confidence=0.50,
    )

    second = world_research_memory.create(
        subject=subject_name,
        source="https://new.example.com",
        decision="ADOPT",
        confidence=0.80,
    )

    latest = world_research_memory.latest(subject_name)

    assert latest is not None
    assert latest.id == second.id
    assert latest.source == "https://new.example.com"
    assert latest.decision == "ADOPT"
    assert latest.confidence == 0.80

    history = world_research_memory.list(
        subject=subject_name,
        limit=10,
    )

    assert history[0].source == "https://new.example.com"
    assert history[1].source == "https://old.example.com"

    world_research_memory.delete(first.id)
    world_research_memory.delete(second.id)


def test_research_memory_preserves_confidence_precision():

    record = world_research_memory.create(
        subject="memory-confidence-precision-test",
        decision="MONITOR",
        confidence=0.87654321,
    )

    loaded = world_research_memory.get(record.id)

    assert loaded is not None
    assert loaded.confidence == 0.87654321

    world_research_memory.delete(record.id)


def test_research_memory_preserves_zero_and_negative_confidence():

    zero = world_research_memory.create(
        subject="memory-zero-confidence-test",
        confidence=0.0,
    )

    negative = world_research_memory.create(
        subject="memory-negative-confidence-test",
        confidence=-0.25,
    )

    zero_loaded = world_research_memory.get(zero.id)
    negative_loaded = world_research_memory.get(negative.id)

    assert zero_loaded is not None
    assert negative_loaded is not None

    assert zero_loaded.confidence == 0.0
    assert negative_loaded.confidence == -0.25

    world_research_memory.delete(zero.id)
    world_research_memory.delete(negative.id)


def test_research_runs_full_discover_understand_compare_test_measure_decide_pipeline():

    subject = ResearchSubject(
        name="full-pipeline-test",
        test_command="python -c \"print('validation ok')\"",
        cost_profile=ResearchCostProfile(
            latency=0.10,
            compute=0.10,
            memory=0.10,
            integration=0.10,
            risk=0.10,
        ),
        risk_profile=ResearchRiskProfile(
            reliability=0.10,
            security=0.10,
            dependency=0.10,
            failure_impact=0.10,
        ),
    )

    evidence = [
        ResearchEvidence(
            source="test-external-model",
            claim="External reasoning model",
            metrics={
                "reasoning_quality": 0.90,
            },
        ),
    ]

    engine = WorldResearchEngine()

    result = engine.research(
        subject=subject,
        evidence=evidence,
    )

    assert result is not None

    assert result.subject.name == "full-pipeline-test"

    assert result.evidence
    assert result.comparisons
    assert result.measurements

    assert any(
        item.metric == "comparison_difference"
        for item in result.measurements
    )

    assert any(
        item.metric == "test_success"
        and item.value == 1.0
        for item in result.measurements
    )

    assert result.decision is not None
    assert result.decision.action in {
        "ADOPT",
        "MONITOR",
        "REJECT",
        "TEST_MORE",
    }

    assert result.cost_profile is not None
    assert result.risk_profile is not None

    stored = world_research_memory.latest(
        "full-pipeline-test",
    )

    assert stored is not None
    assert stored.decision == result.decision.action

    world_research_memory.delete(stored.id)




def test_understand_extracts_numeric_metrics_from_evidence():

    engine = WorldResearchEngine()

    subject = ResearchSubject(
        name="metric-extraction-test",
    )

    evidence = ResearchEvidence(
        source="test-source",
        claim="external-model",
        evidence=[
            "reasoning_quality: 0.90",
            "latency = 0.20",
            "accuracy: 0.85",
            "not_a_metric: unknown",
        ],
        confidence=1.0,
    )

    understood = engine.understand(
        subject,
        [evidence],
    )

    assert len(understood) == 1

    assert understood[0].metrics == {
        "reasoning_quality": 0.90,
        "latency": 0.20,
        "accuracy": 0.85,
    }


def test_research_full_pipeline_extracts_metrics_from_raw_evidence():

    engine = WorldResearchEngine()

    subject = ResearchSubject(
        name="raw-evidence-pipeline-test",
        test_command="python -c \"print('validation ok')\"",
        cost_profile=ResearchCostProfile(
            latency=0.10,
            compute=0.10,
            memory=0.10,
            integration=0.10,
            risk=0.10,
        ),
        risk_profile=ResearchRiskProfile(
            reliability=0.10,
            security=0.10,
            dependency=0.10,
            failure_impact=0.10,
        ),
    )

    evidence = [
        ResearchEvidence(
            source="raw-test-source",
            claim="external reasoning model",
            evidence=[
                "reasoning_quality: 0.90",
            ],
            confidence=1.0,
        ),
    ]

    result = engine.research(
        subject=subject,
        evidence=evidence,
    )

    assert result.evidence
    assert result.evidence[0].metrics == {
        "reasoning_quality": 0.90,
    }

    assert result.comparisons
    assert result.measurements

    assert any(
        item.metric == "comparison_difference"
        for item in result.measurements
    )

    assert any(
        item.metric == "test_success"
        and item.value == 1.0
        for item in result.measurements
    )

    assert result.decision is not None

    stored = world_research_memory.latest(
        "raw-evidence-pipeline-test",
    )

    assert stored is not None

    world_research_memory.delete(stored.id)


def test_gap_detection_missing():

    from backend.app.intelligence.gap_detection_engine import (
        gap_detection_engine,
    )
    from backend.app.models.capability_model import Capability

    capability = Capability(
        name="gap-missing-test",
        category="test",
        description="Missing capability.",
        available=False,
        confidence=0.9,
        verification_status="verified",
        functional_status="unknown",
    )

    gaps = gap_detection_engine.detect_capability(
        capability,
    )

    assert len(gaps) == 1

    gap = gaps[0]

    assert gap.capability == "gap-missing-test"
    assert gap.type == "missing"
    assert gap.severity == 1.0
    assert gap.confidence == 1.0
    assert gap.impact == 0.8
    assert gap.priority == 0.8


def test_gap_detection_broken():

    from backend.app.intelligence.gap_detection_engine import (
        gap_detection_engine,
    )
    from backend.app.models.capability_model import Capability

    capability = Capability(
        name="gap-broken-test",
        category="test",
        description="Broken capability.",
        available=True,
        confidence=0.9,
        verification_status="verified",
        functional_status="non_functional",
    )

    gaps = gap_detection_engine.detect_capability(
        capability,
    )

    assert len(gaps) == 1

    gap = gaps[0]

    assert gap.capability == "gap-broken-test"
    assert gap.type == "broken"
    assert gap.severity == 0.9
    assert gap.confidence == 1.0
    assert gap.impact == 0.9
    assert gap.priority == 0.81


def test_gap_detection_weak():

    from backend.app.intelligence.gap_detection_engine import (
        gap_detection_engine,
    )
    from backend.app.models.capability_model import Capability

    capability = Capability(
        name="gap-weak-test",
        category="test",
        description="Weak capability.",
        available=True,
        confidence=0.4,
        verification_status="verified",
        functional_status="functional",
    )

    gaps = gap_detection_engine.detect_capability(
        capability,
    )

    assert len(gaps) == 1

    gap = gaps[0]

    assert gap.capability == "gap-weak-test"
    assert gap.type == "weak"
    assert gap.severity == 0.6
    assert gap.confidence == 0.4
    assert gap.impact == 0.6
    assert gap.priority == 0.144


def test_gap_detection_outdated_from_research():

    from backend.app.intelligence.gap_detection_engine import (
        gap_detection_engine,
    )
    from backend.app.models.capability_model import Capability

    capability = Capability(
        name="gap-outdated-test",
        category="intelligence",
        description="Old capability.",
        available=True,
        confidence=0.8,
        verification_status="verified",
        functional_status="functional",
    )

    research = {
        "type": "outdated",
        "capability": "gap-outdated-test",
        "severity": 0.7,
        "confidence": 0.9,
        "impact": 0.7,
        "evidence": {
            "source": "world_research",
            "current_version": "1.0",
            "latest_version": "2.0",
        },
    }

    gaps = gap_detection_engine.detect_capability(
        capability,
        research=[research],
    )

    assert len(gaps) == 1

    gap = gaps[0]

    assert gap.capability == "gap-outdated-test"
    assert gap.type == "outdated"
    assert gap.severity == 0.7
    assert gap.confidence == 0.9
    assert gap.impact == 0.7
    assert gap.priority == pytest.approx(0.441)


def test_gap_detection_improvable_from_research():

    from backend.app.intelligence.gap_detection_engine import (
        gap_detection_engine,
    )
    from backend.app.models.capability_model import Capability

    capability = Capability(
        name="gap-improvable-test",
        category="intelligence",
        description="Working capability.",
        available=True,
        confidence=0.8,
        verification_status="verified",
        functional_status="functional",
    )

    research = {
        "type": "improvable",
        "capability": "gap-improvable-test",
        "severity": 0.6,
        "confidence": 0.9,
        "impact": 0.8,
        "evidence": {
            "source": "world_research",
            "qip_value": 0.52,
            "external_value": 0.90,
            "difference": 0.38,
        },
    }

    gaps = gap_detection_engine.detect_capability(
        capability,
        research=[research],
    )

    assert len(gaps) == 1

    gap = gaps[0]

    assert gap.capability == "gap-improvable-test"
    assert gap.type == "improvable"
    assert gap.severity == 0.6
    assert gap.confidence == 0.9
    assert gap.impact == 0.8
    assert gap.priority == pytest.approx(0.432)


def test_gap_detection_opportunity_from_research():

    from backend.app.intelligence.gap_detection_engine import (
        gap_detection_engine,
    )
    from backend.app.models.capability_model import Capability

    capability = Capability(
        name="gap-opportunity-test",
        category="intelligence",
        description="Existing capability.",
        available=True,
        confidence=0.8,
        verification_status="verified",
        functional_status="functional",
    )

    research = {
        "type": "opportunity",
        "capability": "new_reasoning_capability",
        "severity": 0.5,
        "confidence": 0.9,
        "impact": 0.9,
        "evidence": {
            "source": "world_research",
            "external_capability": "new_reasoning_capability",
            "qip_capability": None,
        },
    }

    gaps = gap_detection_engine.detect_capability(
        capability,
        research=[research],
    )

    assert len(gaps) == 1

    gap = gaps[0]

    assert gap.capability == "new_reasoning_capability"
    assert gap.type == "opportunity"
    assert gap.severity == 0.5
    assert gap.confidence == 0.9
    assert gap.impact == 0.9
    assert gap.priority == pytest.approx(0.405)



def test_gap_detection_engine_accepts_research_at_engine_level():

    from backend.app.intelligence.gap_detection_engine import (
        gap_detection_engine,
    )
    from backend.app.models.capability_model import Capability

    capability = Capability(
        name="gap-engine-integration-test",
        category="intelligence",
        description="Research integration capability.",
        available=True,
        confidence=0.8,
        verification_status="verified",
        functional_status="functional",
    )

    research = [
        {
            "type": "improvable",
            "capability": "gap-engine-integration-test",
            "severity": 0.7,
            "confidence": 0.9,
            "impact": 0.8,
            "evidence": {
                "source": "world_research",
                "qip_value": 0.52,
                "external_value": 0.90,
                "difference": 0.38,
            },
        }
    ]

    gaps = gap_detection_engine.detect(
        capabilities=[capability],
        research=research,
    )

    assert len(gaps) == 1

    gap = gaps[0]

    assert gap.capability == "gap-engine-integration-test"
    assert gap.type == "improvable"
    assert gap.severity == 0.7
    assert gap.confidence == 0.9
    assert gap.impact == 0.8
    assert gap.priority == pytest.approx(0.504)

    assert gap.evidence == [
        {
            "source": "world_research",
            "qip_value": 0.52,
            "external_value": 0.90,
            "difference": 0.38,
        }
    ]


def test_gap_detection_from_real_research_result():

    from backend.app.intelligence.gap_detection_engine import (
        gap_detection_engine,
    )
    from backend.app.intelligence.world_research_engine import (
        WorldResearchEngine,
        ResearchSubject,
        ResearchEvidence,
        ResearchComparison,
        ResearchMeasurement,
        ResearchDecision,
    )
    from backend.app.models.capability_model import Capability

    capability = Capability(
        name="real-research-gap-test",
        category="intelligence",
        description="Existing reasoning capability.",
        available=True,
        confidence=0.8,
        verification_status="verified",
        functional_status="functional",
    )

    research_result = WorldResearchEngine().research(
        ResearchSubject(
            name="real-research-gap-test",
        ),
        evidence=[
            ResearchEvidence(
                source="research-test",
                claim="external reasoning capability",
                evidence=[
                    "External reasoning quality is higher.",
                ],
                confidence=1.0,
                metrics={
                    "reasoning_quality": 0.90,
                },
            )
        ],
    )

    gaps = gap_detection_engine.detect_from_research(
        capability=capability,
        research_result=research_result,
    )

    assert gaps

    gap = gaps[0]

    assert gap.capability == "real-research-gap-test"
    assert gap.type == "improvable"

    assert gap.evidence

    assert gap.evidence[0]["source"] == "research-test"
    assert gap.evidence[0]["metric"] == "reasoning_quality"
    assert gap.evidence[0]["external_value"] == 0.90


def test_gap_detection_from_research_does_not_create_false_gap_when_external_is_not_better():

    from backend.app.intelligence.gap_detection_engine import (
        gap_detection_engine,
    )
    from backend.app.intelligence.world_research_engine import (
        ResearchResult,
        ResearchSubject,
        ResearchComparison,
        ResearchMeasurement,
    )
    from backend.app.models.capability_model import Capability

    capability = Capability(
        name="no-false-gap-test",
        category="intelligence",
        description="Existing capability.",
        available=True,
        confidence=0.8,
        verification_status="verified",
        functional_status="functional",
    )

    research_result = ResearchResult(
        subject=ResearchSubject(
            name="no-false-gap-test",
        ),
        comparisons=[
            ResearchComparison(
                subject="no-false-gap-test",
                qip_value=0.90,
                external_value=0.90,
                difference="reasoning_quality: external=0.90, qip=0.90",
            )
        ],
        measurements=[
            ResearchMeasurement(
                metric="comparison_difference",
                value=0.0,
                baseline=0.90,
            )
        ],
    )

    gaps = gap_detection_engine.detect_from_research(
        capability=capability,
        research_result=research_result,
    )

    assert gaps == []




def test_gap_detection_from_research_does_not_create_gap_when_external_is_worse():

    from backend.app.intelligence.gap_detection_engine import (
        gap_detection_engine,
    )
    from backend.app.intelligence.world_research_engine import (
        ResearchResult,
        ResearchSubject,
        ResearchComparison,
        ResearchMeasurement,
    )
    from backend.app.models.capability_model import Capability

    capability = Capability(
        name="external-worse-test",
        category="intelligence",
        description="Existing stronger capability.",
        available=True,
        confidence=0.9,
        verification_status="verified",
        functional_status="functional",
    )

    research_result = ResearchResult(
        subject=ResearchSubject(
            name="external-worse-test",
        ),
        comparisons=[
            ResearchComparison(
                subject="external-worse-test",
                qip_value=0.90,
                external_value=0.70,
                difference="reasoning_quality: external=0.70, qip=0.90",
            )
        ],
        measurements=[
            ResearchMeasurement(
                metric="comparison_difference",
                value=-0.20,
                baseline=0.90,
            )
        ],
    )

    gaps = gap_detection_engine.detect_from_research(
        capability=capability,
        research_result=research_result,
    )

    assert gaps == []


def test_world_research_to_gap_detection_end_to_end():

    from backend.app.intelligence.world_research_engine import (
        WorldResearchEngine,
        ResearchSubject,
        ResearchEvidence,
    )
    from backend.app.intelligence.gap_detection_engine import (
        gap_detection_engine,
    )
    from backend.app.models.capability_model import Capability

    capability = Capability(
        name="chapter6-e2e-reasoning",
        category="intelligence",
        description="QIP reasoning capability.",
        available=True,
        confidence=0.80,
        verification_status="verified",
        functional_status="functional",
    )

    subject = ResearchSubject(
        name="chapter6-e2e-reasoning",
    )

    research_result = WorldResearchEngine().research(
        subject,
        evidence=[
            ResearchEvidence(
                source="chapter6-e2e",
                claim="External reasoning system",
                evidence=[
                    "External system demonstrates higher reasoning quality."
                ],
                confidence=0.95,
                metrics={
                    "reasoning_quality": 0.95,
                },
            )
        ],
    )

    assert research_result is not None
    assert research_result.evidence
    assert research_result.comparisons
    assert research_result.measurements
    assert research_result.decision is not None

    gaps = gap_detection_engine.detect_from_research(
        capability=capability,
        research_result=research_result,
    )

    assert len(gaps) == 1

    gap = gaps[0]

    assert gap.capability == "chapter6-e2e-reasoning"
    assert gap.type == "improvable"

    assert gap.severity > 0.0
    assert gap.confidence > 0.0
    assert gap.impact > 0.0
    assert gap.priority > 0.0

    assert gap.evidence


def test_gap_detection_combines_capability_and_research_gaps():

    from backend.app.intelligence.gap_detection_engine import (
        gap_detection_engine,
    )
    from backend.app.intelligence.world_research_engine import (
        ResearchResult,
        ResearchSubject,
        ResearchComparison,
        ResearchMeasurement,
        ResearchEvidence,
    )
    from backend.app.models.capability_model import Capability

    capability = Capability(
        name="chapter6-combined-test",
        category="intelligence",
        description="Weak existing capability.",
        available=True,
        confidence=0.4,
        verification_status="verified",
        functional_status="functional",
    )

    research_result = ResearchResult(
        subject=ResearchSubject(
            name="chapter6-combined-test",
        ),
        evidence=[
            ResearchEvidence(
                source="chapter6-combined",
                claim="External system is better.",
                evidence=[
                    "External reasoning quality is higher."
                ],
                confidence=0.95,
                metrics={
                    "reasoning_quality": 0.90,
                },
            )
        ],
        comparisons=[
            ResearchComparison(
                subject="chapter6-combined-test",
                qip_value=0.40,
                external_value=0.90,
                difference=(
                    "reasoning_quality: "
                    "external=0.90, qip=0.40"
                ),
            )
        ],
        measurements=[
            ResearchMeasurement(
                metric="comparison_difference",
                value=0.50,
                baseline=0.40,
            )
        ],
    )

    research = [
        {
            "type": "improvable",
            "capability": "chapter6-combined-test",
            "severity": 0.5,
            "confidence": 0.95,
            "impact": 0.5,
            "evidence": {
                "source": "chapter6-combined",
                "metric": "reasoning_quality",
                "qip_value": 0.40,
                "external_value": 0.90,
                "difference": 0.50,
            },
        }
    ]

    gaps = gap_detection_engine.detect(
        capabilities=[capability],
        research=research,
    )

    capability_gaps = [
        gap
        for gap in gaps
        if gap.type == "weak"
    ]

    research_gaps = [
        gap
        for gap in gaps
        if gap.type == "improvable"
    ]

    assert capability_gaps
    assert research_gaps

    assert any(
        gap.capability == "chapter6-combined-test"
        for gap in capability_gaps
    )

    assert any(
        gap.capability == "chapter6-combined-test"
        for gap in research_gaps
    )


def test_gap_detection_detect_accepts_real_research_results():

    from backend.app.intelligence.gap_detection_engine import (
        gap_detection_engine,
    )
    from backend.app.intelligence.world_research_engine import (
        WorldResearchEngine,
        ResearchSubject,
        ResearchEvidence,
    )
    from backend.app.models.capability_model import Capability

    capability = Capability(
        name="chapter6-unified-api",
        category="intelligence",
        description="Existing capability.",
        available=True,
        confidence=0.80,
        verification_status="verified",
        functional_status="functional",
    )

    research_result = WorldResearchEngine().research(
        ResearchSubject(
            name="chapter6-unified-api",
        ),
        evidence=[
            ResearchEvidence(
                source="chapter6-unified",
                claim="External system performs better.",
                evidence=[
                    "External reasoning quality is higher."
                ],
                confidence=0.95,
                metrics={
                    "reasoning_quality": 0.95,
                },
            )
        ],
    )

    gaps = gap_detection_engine.detect(
        capabilities=[capability],
        research_results=[research_result],
    )

    assert len(gaps) == 1

    gap = gaps[0]

    assert gap.capability == "chapter6-unified-api"
    assert gap.type == "improvable"
    assert gap.priority > 0.0


def test_gap_detection_does_not_duplicate_same_research_gap():

    from backend.app.intelligence.gap_detection_engine import (
        gap_detection_engine,
    )
    from backend.app.intelligence.world_research_engine import (
        WorldResearchEngine,
        ResearchSubject,
        ResearchEvidence,
    )
    from backend.app.models.capability_model import Capability

    capability = Capability(
        name="chapter6-no-duplicate",
        category="intelligence",
        description="Existing capability.",
        available=True,
        confidence=0.80,
        verification_status="verified",
        functional_status="functional",
    )

    evidence = ResearchEvidence(
        source="chapter6-no-duplicate",
        claim="External system performs better.",
        evidence=[
            "External reasoning quality is higher."
        ],
        confidence=0.95,
        metrics={
            "reasoning_quality": 0.95,
        },
    )

    research_result = WorldResearchEngine().research(
        ResearchSubject(
            name="chapter6-no-duplicate",
        ),
        evidence=[evidence],
    )

    research = [
        {
            "type": "improvable",
            "capability": "chapter6-no-duplicate",
            "severity": 0.15,
            "confidence": 0.95,
            "impact": 0.15,
            "evidence": {
                "source": "chapter6-no-duplicate",
                "metric": "reasoning_quality",
            },
        }
    ]

    gaps = gap_detection_engine.detect(
        capabilities=[capability],
        research=research,
        research_results=[research_result],
    )

    matching = [
        gap
        for gap in gaps
        if gap.capability == "chapter6-no-duplicate"
        and gap.type == "improvable"
    ]

    assert len(matching) == 1


def test_gap_detection_keeps_distinct_research_gaps():

    from backend.app.intelligence.gap_detection_engine import (
        gap_detection_engine,
    )
    from backend.app.models.capability_model import Capability

    capability = Capability(
        name="chapter6-distinct-gaps",
        category="intelligence",
        description="Existing capability.",
        available=True,
        confidence=0.80,
        verification_status="verified",
        functional_status="functional",
    )

    research = [
        {
            "type": "improvable",
            "capability": "chapter6-distinct-gaps",
            "severity": 0.5,
            "confidence": 0.9,
            "impact": 0.5,
            "evidence": {
                "source": "research-a",
                "metric": "reasoning_quality",
                "qip_value": 0.50,
                "external_value": 0.90,
                "difference": 0.40,
            },
        },
        {
            "type": "improvable",
            "capability": "chapter6-distinct-gaps",
            "severity": 0.4,
            "confidence": 0.9,
            "impact": 0.4,
            "evidence": {
                "source": "research-a",
                "metric": "latency",
                "qip_value": 0.80,
                "external_value": 0.95,
                "difference": 0.15,
            },
        },
    ]

    gaps = gap_detection_engine.detect(
        capabilities=[capability],
        research=research,
    )

    matching = [
        gap
        for gap in gaps
        if gap.capability == "chapter6-distinct-gaps"
        and gap.type == "improvable"
    ]

    assert len(matching) == 2

    metrics = {
        evidence.get("metric")
        for gap in matching
        for evidence in gap.evidence
        if isinstance(evidence, dict)
    }

    assert metrics == {
        "reasoning_quality",
        "latency",
    }


def test_gap_detection_from_real_research_detects_outdated():

    from backend.app.intelligence.gap_detection_engine import (
        gap_detection_engine,
    )
    from backend.app.intelligence.world_research_engine import (
        ResearchResult,
        ResearchSubject,
        ResearchEvidence,
    )
    from backend.app.models.capability_model import Capability

    capability = Capability(
        name="chapter6-outdated-real",
        category="intelligence",
        description="Existing capability.",
        available=True,
        confidence=0.80,
        verification_status="verified",
        functional_status="functional",
    )

    research_result = ResearchResult(
        subject=ResearchSubject(
            name="chapter6-outdated-real",
        ),
        evidence=[
            ResearchEvidence(
                source="world-research",
                claim="Capability version is outdated.",
                evidence=[
                    "Current version is 1.0.",
                    "Latest version is 2.0.",
                ],
                confidence=0.95,
                metrics={},
            )
        ],
    )

    research_result.evidence[0].metrics = {
        "current_version": 1.0,
        "latest_version": 2.0,
    }

    gaps = gap_detection_engine.detect_from_research(
        capability=capability,
        research_result=research_result,
    )

    outdated = [
        gap
        for gap in gaps
        if gap.type == "outdated"
    ]

    assert len(outdated) == 1

    gap = outdated[0]

    assert gap.capability == "chapter6-outdated-real"
    assert gap.severity > 0.0
    assert gap.confidence == 0.95
    assert gap.impact > 0.0
    assert gap.priority > 0.0
    assert gap.evidence


def test_gap_detection_from_real_research_does_not_mark_current_version_outdated():

    from backend.app.intelligence.gap_detection_engine import (
        gap_detection_engine,
    )
    from backend.app.intelligence.world_research_engine import (
        ResearchResult,
        ResearchSubject,
        ResearchEvidence,
    )
    from backend.app.models.capability_model import Capability

    capability = Capability(
        name="chapter6-current-version",
        category="intelligence",
        description="Current capability.",
        available=True,
        confidence=0.80,
        verification_status="verified",
        functional_status="functional",
    )

    research_result = ResearchResult(
        subject=ResearchSubject(
            name="chapter6-current-version",
        ),
        evidence=[
            ResearchEvidence(
                source="world-research",
                claim="Capability is current.",
                evidence=[
                    "Current version is 2.0.",
                    "Latest version is 2.0.",
                ],
                confidence=0.95,
                metrics={
                    "current_version": 2.0,
                    "latest_version": 2.0,
                },
            )
        ],
    )

    gaps = gap_detection_engine.detect_from_research(
        capability=capability,
        research_result=research_result,
    )

    outdated = [
        gap
        for gap in gaps
        if gap.type == "outdated"
    ]

    assert outdated == []


def test_gap_detection_from_real_research_detects_opportunity():

    from backend.app.intelligence.gap_detection_engine import (
        gap_detection_engine,
    )
    from backend.app.intelligence.world_research_engine import (
        ResearchResult,
        ResearchSubject,
        ResearchEvidence,
    )
    from backend.app.models.capability_model import Capability

    capability = Capability(
        name="chapter6-opportunity-existing",
        category="intelligence",
        description="Existing QIP capability.",
        available=True,
        confidence=0.80,
        verification_status="verified",
        functional_status="functional",
    )

    research_result = ResearchResult(
        subject=ResearchSubject(
            name="external-new-capability",
        ),
        evidence=[
            ResearchEvidence(
                source="world-research",
                claim="External system has a capability QIP does not have.",
                evidence=[
                    "External system supports advanced planning.",
                ],
                confidence=0.95,
                metrics={
                    "external_capability": 1.0,
                    "qip_capability": 0.0,
                },
            )
        ],
    )

    gaps = gap_detection_engine.detect_from_research(
        capability=capability,
        research_result=research_result,
    )

    opportunities = [
        gap
        for gap in gaps
        if gap.type == "opportunity"
    ]

    assert len(opportunities) == 1

    gap = opportunities[0]

    assert gap.capability == "external-new-capability"
    assert gap.severity > 0.0
    assert gap.confidence == 0.95
    assert gap.impact > 0.0
    assert gap.priority > 0.0
    assert gap.evidence


def test_gap_detection_from_real_research_does_not_create_existing_opportunity():

    from backend.app.intelligence.gap_detection_engine import (
        gap_detection_engine,
    )
    from backend.app.intelligence.world_research_engine import (
        ResearchResult,
        ResearchSubject,
        ResearchEvidence,
    )
    from backend.app.models.capability_model import Capability

    capability = Capability(
        name="chapter6-existing-opportunity",
        category="intelligence",
        description="QIP already has this capability.",
        available=True,
        confidence=0.90,
        verification_status="verified",
        functional_status="functional",
    )

    research_result = ResearchResult(
        subject=ResearchSubject(
            name="chapter6-existing-opportunity",
        ),
        evidence=[
            ResearchEvidence(
                source="world-research",
                claim="External system has the capability.",
                evidence=[
                    "External system supports advanced planning."
                ],
                confidence=0.95,
                metrics={
                    "external_capability": 1.0,
                    "qip_capability": 1.0,
                },
            )
        ],
    )

    gaps = gap_detection_engine.detect_from_research(
        capability=capability,
        research_result=research_result,
    )

    opportunities = [
        gap
        for gap in gaps
        if gap.type == "opportunity"
    ]

    assert opportunities == []

