
def test_development_planner_builds_task_from_capability_gap():

    from backend.app.intelligence.development_planner import (
        development_planner,
    )
    from backend.app.intelligence.capability_gap import (
        CapabilityGap,
    )

    gap = CapabilityGap(
        capability="reasoning",
        type="improvable",
        severity=0.7,
        confidence=0.9,
        impact=0.8,
        evidence=[
            {
                "source": "world_research",
                "metric": "reasoning_quality",
                "difference": 0.25,
            }
        ],
    )

    plan = development_planner.build_from_gaps(
        gaps=[gap],
    )

    assert plan.success is True
    assert len(plan.tasks) == 1

    task = plan.tasks[0]

    assert task.capability == "reasoning"
    assert task.gap_type == "improvable"
    assert task.priority == gap.priority
    assert task.status == "proposed"
    assert task.title
    assert task.objective
    assert task.why
    assert task.expected_benefit


def test_development_planner_builds_all_gap_types():

    from backend.app.intelligence.development_planner import (
        development_planner,
    )
    from backend.app.intelligence.capability_gap import (
        CapabilityGap,
    )

    gap_types = [
        "missing",
        "weak",
        "broken",
        "outdated",
        "improvable",
        "opportunity",
    ]

    gaps = [
        CapabilityGap(
            capability=f"capability-{gap_type}",
            type=gap_type,
            severity=0.7,
            confidence=0.9,
            impact=0.8,
            evidence=[
                {
                    "source": "chapter6-test",
                    "type": gap_type,
                }
            ],
        )
        for gap_type in gap_types
    ]

    plan = development_planner.build_from_gaps(
        gaps=gaps,
    )

    assert plan.success is True
    assert len(plan.tasks) == 6

    tasks_by_type = {
        task.gap_type: task
        for task in plan.tasks
    }

    assert set(tasks_by_type) == set(gap_types)

    for gap_type in gap_types:

        task = tasks_by_type[gap_type]

        assert task.capability == (
            f"capability-{gap_type}"
        )

        assert task.priority > 0.0
        assert task.status == "proposed"
        assert task.title
        assert task.objective
        assert task.why
        assert task.expected_benefit


def test_development_planner_preserves_gap_priority():

    from backend.app.intelligence.development_planner import (
        development_planner,
    )
    from backend.app.intelligence.capability_gap import (
        CapabilityGap,
    )

    gap = CapabilityGap(
        capability="priority-test",
        type="improvable",
        severity=0.91,
        confidence=0.83,
        impact=0.77,
        evidence=[
            {
                "source": "chapter6",
                "metric": "test_metric",
            }
        ],
    )

    expected_priority = gap.priority

    plan = development_planner.build_from_gaps(
        gaps=[gap],
    )

    assert plan.success is True
    assert len(plan.tasks) == 1

    task = plan.tasks[0]

    assert task.priority == expected_priority


def test_development_planner_preserves_gap_evidence_and_builds_why():

    from backend.app.intelligence.development_planner import (
        development_planner,
    )
    from backend.app.intelligence.capability_gap import (
        CapabilityGap,
    )

    evidence = [
        {
            "source": "world_research",
            "metric": "reasoning_quality",
            "qip_value": 0.52,
            "external_value": 0.90,
            "difference": 0.38,
        }
    ]

    gap = CapabilityGap(
        capability="reasoning",
        type="improvable",
        severity=0.6,
        confidence=0.95,
        impact=0.8,
        evidence=evidence,
    )

    plan = development_planner.build_from_gaps(
        gaps=[gap],
    )

    assert plan.success is True
    assert len(plan.tasks) == 1

    task = plan.tasks[0]

    assert task.evidence == [
        str(item)
        for item in evidence
    ]

    assert task.why
    assert "evidence" in task.why.lower()


def test_development_planner_builds_expected_benefit_by_gap_type():

    from backend.app.intelligence.development_planner import (
        development_planner,
    )
    from backend.app.intelligence.capability_gap import (
        CapabilityGap,
    )

    gaps = [
        CapabilityGap(
            capability=f"benefit-{gap_type}",
            type=gap_type,
            severity=0.7,
            confidence=0.9,
            impact=0.8,
            evidence=[
                {
                    "source": "chapter6",
                    "type": gap_type,
                }
            ],
        )
        for gap_type in [
            "missing",
            "weak",
            "broken",
            "outdated",
            "improvable",
            "opportunity",
        ]
    ]

    plan = development_planner.build_from_gaps(
        gaps=gaps,
    )

    assert plan.success is True
    assert len(plan.tasks) == 6

    for task in plan.tasks:
        assert task.expected_benefit
        assert task.expected_benefit.strip()

    benefits = {
        task.gap_type: task.expected_benefit
        for task in plan.tasks
    }

    assert benefits["missing"] == (
        "Restore missing capability coverage."
    )

    assert benefits["weak"] == (
        "Increase capability reliability."
    )

    assert benefits["broken"] == (
        "Restore functional capability."
    )

    assert benefits["outdated"] == (
        "Bring capability closer to the current baseline."
    )

    assert benefits["improvable"] == (
        "Improve measured capability performance."
    )

    assert benefits["opportunity"] == (
        "Evaluate potential new capability."
    )


def test_development_planner_builds_bounded_risk_from_gap_confidence():

    from backend.app.intelligence.development_planner import (
        development_planner,
    )
    from backend.app.intelligence.capability_gap import (
        CapabilityGap,
    )

    gaps = [
        CapabilityGap(
            capability="high-confidence",
            type="improvable",
            severity=0.7,
            confidence=0.9,
            impact=0.8,
            evidence=[{"source": "chapter6"}],
        ),
        CapabilityGap(
            capability="low-confidence",
            type="improvable",
            severity=0.7,
            confidence=0.2,
            impact=0.8,
            evidence=[{"source": "chapter6"}],
        ),
    ]

    plan = development_planner.build_from_gaps(
        gaps=gaps,
    )

    assert plan.success is True
    assert len(plan.tasks) == 2

    tasks = {
        task.capability: task
        for task in plan.tasks
    }

    high = tasks["high-confidence"]
    low = tasks["low-confidence"]

    assert 0.0 <= high.risk <= 1.0
    assert 0.0 <= low.risk <= 1.0

    assert high.risk == 0.1
    assert low.risk == 0.8

    assert low.risk > high.risk


def test_development_planner_initializes_dependencies_safely():

    from backend.app.intelligence.development_planner import (
        development_planner,
    )
    from backend.app.intelligence.capability_gap import (
        CapabilityGap,
    )

    gap = CapabilityGap(
        capability="dependency-test",
        type="improvable",
        severity=0.7,
        confidence=0.9,
        impact=0.8,
        evidence=[
            {
                "source": "chapter6",
                "metric": "reasoning_quality",
            }
        ],
    )

    plan = development_planner.build_from_gaps(
        gaps=[gap],
    )

    assert plan.success is True
    assert len(plan.tasks) == 1

    task = plan.tasks[0]

    assert isinstance(task.dependencies, list)
    assert task.dependencies == []

    task.dependencies.append("test-dependency")

    second_plan = development_planner.build_from_gaps(
        gaps=[gap],
    )

    assert second_plan.tasks[0].dependencies == []


def test_development_planner_preserves_explicit_files():

    from backend.app.intelligence.development_planner import (
        development_planner,
    )
    from backend.app.intelligence.capability_gap import (
        CapabilityGap,
    )

    gap = CapabilityGap(
        capability="file-impact-test",
        type="improvable",
        severity=0.7,
        confidence=0.9,
        impact=0.8,
        evidence=[
            {
                "source": "chapter6",
                "metric": "reasoning_quality",
            }
        ],
    )

    plan = development_planner.build_from_gaps(
        gaps=[gap],
        files_by_capability={
            "file-impact-test": [
                "backend/app/intelligence/example.py",
                "tests/test_example.py",
            ],
        },
    )

    assert plan.success is True
    assert len(plan.tasks) == 1

    task = plan.tasks[0]

    assert task.files == [
        "backend/app/intelligence/example.py",
        "tests/test_example.py",
    ]


def test_development_planner_preserves_explicit_implementation_plan():

    from backend.app.intelligence.development_planner import (
        development_planner,
    )
    from backend.app.intelligence.capability_gap import (
        CapabilityGap,
    )

    gap = CapabilityGap(
        capability="implementation-plan-test",
        type="improvable",
        severity=0.7,
        confidence=0.9,
        impact=0.8,
        evidence=[
            {
                "source": "chapter6",
                "metric": "reasoning_quality",
            }
        ],
    )

    implementation_plan = [
        "Inspect the affected capability.",
        "Implement the minimal improvement.",
        "Add regression coverage.",
        "Run validation tests.",
    ]

    plan = development_planner.build_from_gaps(
        gaps=[gap],
        implementation_plan_by_capability={
            "implementation-plan-test": implementation_plan,
        },
    )

    assert plan.success is True
    assert len(plan.tasks) == 1

    task = plan.tasks[0]

    assert task.implementation_plan == implementation_plan


def test_development_planner_preserves_explicit_test_plan():

    from backend.app.intelligence.development_planner import (
        development_planner,
    )
    from backend.app.intelligence.capability_gap import (
        CapabilityGap,
    )

    gap = CapabilityGap(
        capability="test-plan-test",
        type="improvable",
        severity=0.7,
        confidence=0.9,
        impact=0.8,
        evidence=[
            {
                "source": "chapter6",
                "metric": "reasoning_quality",
            }
        ],
    )

    test_plan = [
        "Run unit tests.",
        "Run integration tests.",
        "Run regression tests.",
    ]

    plan = development_planner.build_from_gaps(
        gaps=[gap],
        test_plan_by_capability={
            "test-plan-test": test_plan,
        },
    )

    assert plan.success is True
    assert len(plan.tasks) == 1

    task = plan.tasks[0]

    assert task.test_plan == test_plan


def test_development_planner_preserves_explicit_rollback_plan():

    from backend.app.intelligence.development_planner import (
        development_planner,
    )
    from backend.app.intelligence.capability_gap import (
        CapabilityGap,
    )

    gap = CapabilityGap(
        capability="rollback-plan-test",
        type="improvable",
        severity=0.7,
        confidence=0.9,
        impact=0.8,
        evidence=[
            {
                "source": "chapter6",
                "metric": "reasoning_quality",
            }
        ],
    )

    rollback_plan = [
        "Restore the previous implementation.",
        "Revert the related changes.",
        "Run regression tests.",
        "Verify the previous capability state.",
    ]

    plan = development_planner.build_from_gaps(
        gaps=[gap],
        rollback_plan_by_capability={
            "rollback-plan-test": rollback_plan,
        },
    )

    assert plan.success is True
    assert len(plan.tasks) == 1

    task = plan.tasks[0]

    assert task.rollback_plan == rollback_plan


def test_development_planner_builds_complete_plan_from_gap():

    from backend.app.intelligence.development_planner import (
        development_planner,
    )
    from backend.app.intelligence.capability_gap import (
        CapabilityGap,
    )

    gap = CapabilityGap(
        capability="complete-plan-test",
        type="improvable",
        severity=0.7,
        confidence=0.9,
        impact=0.8,
        evidence=[
            {
                "source": "world_research",
                "metric": "reasoning_quality",
                "qip_value": 0.52,
                "external_value": 0.90,
                "difference": 0.38,
            }
        ],
    )

    plan = development_planner.build_from_gaps(
        gaps=[gap],
        files_by_capability={
            "complete-plan-test": [
                "backend/app/intelligence/example.py",
                "tests/test_example.py",
            ],
        },
        implementation_plan_by_capability={
            "complete-plan-test": [
                "Inspect the affected capability.",
                "Implement the minimal improvement.",
                "Add regression coverage.",
            ],
        },
        test_plan_by_capability={
            "complete-plan-test": [
                "Run unit tests.",
                "Run regression tests.",
            ],
        },
        rollback_plan_by_capability={
            "complete-plan-test": [
                "Restore the previous implementation.",
                "Run regression tests.",
            ],
        },
    )

    assert plan.success is True
    assert len(plan.tasks) == 1

    task = plan.tasks[0]

    assert task.capability == "complete-plan-test"
    assert task.gap_type == "improvable"

    assert task.priority == gap.priority

    assert task.evidence
    assert task.why
    assert task.expected_benefit

    assert 0.0 <= task.risk <= 1.0

    assert task.dependencies == []

    assert task.files == [
        "backend/app/intelligence/example.py",
        "tests/test_example.py",
    ]

    assert task.implementation_plan == [
        "Inspect the affected capability.",
        "Implement the minimal improvement.",
        "Add regression coverage.",
    ]

    assert task.test_plan == [
        "Run unit tests.",
        "Run regression tests.",
    ]

    assert task.rollback_plan == [
        "Restore the previous implementation.",
        "Run regression tests.",
    ]

    assert task.status == "proposed"


def test_development_specification_preserves_complete_development_task():

    from backend.app.intelligence.development_planner import (
        DevelopmentTask,
    )
    from backend.app.intelligence.development_specification import (
        development_specification_builder,
    )

    task = DevelopmentTask(
        title="Improve reasoning",
        objective="Improve measured reasoning performance.",
        priority=0.432,
        status="approved",
        evidence=[
            "world_research: reasoning_quality",
        ],
        gap_type="improvable",
        capability="reasoning",
        why="External measured performance is higher.",
        expected_benefit=(
            "Improve measured capability performance."
        ),
        risk=0.1,
        dependencies=[
            "research validation",
        ],
        files=[
            "backend/app/intelligence/example.py",
            "tests/test_example.py",
        ],
        implementation_plan=[
            "Inspect the affected capability.",
            "Implement the minimal improvement.",
        ],
        test_plan=[
            "Run unit tests.",
            "Run regression tests.",
        ],
        rollback_plan=[
            "Restore the previous implementation.",
            "Run regression tests.",
        ],
    )

    specification = (
        development_specification_builder.build(
            task
        )
    )

    assert specification.title == task.title
    assert specification.objective == task.objective
    assert specification.priority == task.priority
    assert specification.evidence == task.evidence

    assert specification.gap_type == task.gap_type
    assert specification.capability == task.capability
    assert specification.why == task.why
    assert (
        specification.expected_benefit
        == task.expected_benefit
    )
    assert specification.risk == task.risk
    assert (
        specification.dependencies
        == task.dependencies
    )
    assert specification.files == task.files
    assert (
        specification.implementation_plan
        == task.implementation_plan
    )
    assert specification.test_plan == task.test_plan
    assert (
        specification.rollback_plan
        == task.rollback_plan
    )


def test_development_specification_requires_approved_task():

    from backend.app.intelligence.development_planner import (
        DevelopmentTask,
    )
    from backend.app.intelligence.development_specification import (
        development_specification_builder,
    )

    task = DevelopmentTask(
        title="Unapproved task",
        objective="Should not be specified yet.",
        priority=0.5,
        status="proposed",
        evidence=[
            "chapter7-test",
        ],
    )

    try:
        development_specification_builder.build(
            task
        )
    except ValueError as exc:
        assert "approved" in str(exc).lower()
    else:
        raise AssertionError(
            "Unapproved task was incorrectly accepted."
        )


def test_development_specification_copies_mutable_plan_fields():

    from backend.app.intelligence.development_planner import (
        DevelopmentTask,
    )
    from backend.app.intelligence.development_specification import (
        development_specification_builder,
    )

    task = DevelopmentTask(
        title="Copy isolation",
        objective="Verify specification isolation.",
        priority=0.5,
        status="approved",
        evidence=["evidence"],
        dependencies=["dependency"],
        files=["backend/app/example.py"],
        implementation_plan=["implement"],
        test_plan=["test"],
        rollback_plan=["rollback"],
    )

    specification = (
        development_specification_builder.build(
            task
        )
    )

    specification.dependencies.append(
        "new-dependency"
    )
    specification.files.append(
        "new-file.py"
    )
    specification.implementation_plan.append(
        "new-step"
    )
    specification.test_plan.append(
        "new-test"
    )
    specification.rollback_plan.append(
        "new-rollback"
    )

    assert task.dependencies == [
        "dependency"
    ]

    assert task.files == [
        "backend/app/example.py"
    ]

    assert task.implementation_plan == [
        "implement"
    ]

    assert task.test_plan == [
        "test"
    ]

    assert task.rollback_plan == [
        "rollback"
    ]

