from backend.app.intelligence.execution_plan import ExecutionPlan
from backend.app.intelligence.rule_engine import rule_engine


def test_rule_engine_enables_memory():
    plan = ExecutionPlan(
        prompt="remember my previous conversation"
    )

    result = rule_engine.apply(plan)

    assert result.use_memory is True


def test_rule_engine_enables_knowledge():
    plan = ExecutionPlan(
        prompt="analyze this PDF document"
    )

    result = rule_engine.apply(plan)

    assert result.use_knowledge is True


def test_rule_engine_selects_multi_workflow():
    plan = ExecutionPlan(
        prompt="compare these approaches and analyze the differences"
    )

    result = rule_engine.apply(plan)

    assert result.workflow == "multi"


def test_rule_engine_can_apply_multiple_rules():
    plan = ExecutionPlan(
        prompt="remember the previous PDF document and compare it"
    )

    result = rule_engine.apply(plan)

    assert result.use_memory is True
    assert result.use_knowledge is True
    assert result.workflow == "multi"


def test_rule_engine_does_not_change_unrelated_defaults():
    plan = ExecutionPlan(
        prompt="hello"
    )

    result = rule_engine.apply(plan)

    assert result.use_memory is False
    assert result.use_knowledge is False
    assert result.workflow == "parallel"
