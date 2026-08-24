from backend.app.memory.memory_manager import memory_manager


def test_world_research_memory_crud():

    record = memory_manager.create_world_research(
        subject="reasoning-model-test",
        source="https://example.com/model",
        decision="MONITOR",
        confidence=0.165,
        evidence=[
            {
                "source": "benchmark",
                "claim": "quality",
            }
        ],
        comparisons=[
            {
                "qip_value": 0.735,
                "external_value": 0.9,
            }
        ],
        measurements=[
            {
                "metric": "comparison_difference",
                "value": 0.165,
            }
        ],
    )

    assert record.id is not None
    record_id = record.id

    loaded = memory_manager.get_world_research(
        record_id,
    )

    assert loaded is not None
    assert loaded.subject == "reasoning-model-test"
    assert loaded.decision == "MONITOR"
    assert loaded.confidence == 0.165

    records = memory_manager.list_world_research(
        subject="reasoning-model-test",
    )

    assert any(
        item.id == record_id
        for item in records
    )

    assert memory_manager.delete_world_research(
        record_id,
    ) is True

    assert memory_manager.get_world_research(
        record_id,
    ) is None
from backend.app.memory.world_research_memory import (
    world_research_memory,
)


def test_world_research_latest():

    first = world_research_memory.create(
        subject="history-test",
        decision="REJECT",
        confidence=0.10,
    )

    second = world_research_memory.create(
        subject="history-test",
        decision="MONITOR",
        confidence=0.165,
    )

    latest = world_research_memory.latest(
        "history-test",
    )

    assert latest is not None
    assert latest.id == second.id
    assert latest.decision == "MONITOR"
    assert latest.confidence == 0.165

    world_research_memory.delete(first.id)
    world_research_memory.delete(second.id)
from backend.app.memory.world_research_memory import (
    world_research_memory,
)


def test_create_persists_cost_profile():

    record = world_research_memory.create(
        subject="cost-profile-test",
        decision="MONITOR",
        confidence=0.15,
        cost_profile={
            "latency": 0.10,
            "compute": 0.20,
            "memory": 0.10,
            "integration": 0.15,
            "risk": 0.05,
        },
    )

    assert record.cost_profile is not None
from backend.app.memory.world_research_memory import (
    world_research_memory,
)


def test_cost_profile_survives_database_read():

    record = world_research_memory.create(
        subject="cost-profile-read-test",
        decision="MONITOR",
        confidence=0.15,
        cost_profile={
            "latency": 0.10,
            "compute": 0.20,
            "memory": 0.10,
            "integration": 0.15,
            "risk": 0.05,
        },
    )

    loaded = world_research_memory.get(record.id)

    assert loaded is not None

    import json

    profile = json.loads(loaded.cost_profile)

    assert profile["latency"] == 0.10
    assert profile["compute"] == 0.20
    assert profile["memory"] == 0.10
    assert profile["integration"] == 0.15
    assert profile["risk"] == 0.05
from backend.app.memory.world_research_memory import (
    world_research_memory,
)


def test_create_persists_risk_profile():

    record = world_research_memory.create(
        subject="risk-profile-test",
        decision="MONITOR",
        confidence=0.15,
        risk_profile={
            "reliability": 0.10,
            "security": 0.20,
            "dependency": 0.30,
            "failure_impact": 0.40,
        },
    )

    assert record.risk_profile is not None
