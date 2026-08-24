from backend.app.intelligence.intelligence_core import IntelligenceCore


def test_intelligence_core_applies_rule_engine():
    intelligence = IntelligenceCore()

    result = intelligence.analyze(
        "remember the previous PDF document and compare it"
    )

    plan = result.execution_plan

    assert plan.use_memory is True
    assert plan.use_knowledge is True
    assert plan.workflow == "multi"
