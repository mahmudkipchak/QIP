
def test_development_task_adapter_converts_approved_task_to_autonomous_task():

    from backend.app.intelligence.development_planner import (
        DevelopmentTask,
    )
    from backend.app.intelligence.development_task_adapter import (
        development_task_adapter,
    )
    from backend.app.intelligence.autonomous_task import (
        AutonomousTask,
    )

    task = DevelopmentTask(
        title="Improve reasoning",
        objective="Improve measured reasoning performance.",
        priority=0.8,
        status="approved",
        evidence=[
            "world_research: reasoning_quality",
        ],
        gap_type="improvable",
        capability="reasoning",
        why="External reasoning quality is higher.",
        expected_benefit=(
            "Improve measured reasoning performance."
        ),
        risk=0.1,
        dependencies=[],
        files=[
            "backend/app/intelligence/example.py",
        ],
        implementation_plan=[
            "Inspect the affected capability.",
            "Implement the minimal improvement.",
        ],
        test_plan=[
            "Run regression tests.",
        ],
        rollback_plan=[
            "Restore the previous implementation.",
        ],
    )

    autonomous_task = development_task_adapter.to_autonomous_task(
        task=task,
        working_directory="C:\\Projects\\QIP",
        source_code="example source",
        target_path="backend/app/intelligence/example.py",
        test_command="python -m pytest -q",
    )

    assert isinstance(
        autonomous_task,
        AutonomousTask,
    )

    assert (
        autonomous_task.working_directory
        == "C:\\Projects\\QIP"
    )

    assert (
        autonomous_task.source_code
        == "example source"
    )

    assert (
        autonomous_task.target_path
        == "backend/app/intelligence/example.py"
    )

    assert (
        autonomous_task.test_command
        == "python -m pytest -q"
    )

    assert (
        autonomous_task.diagnosis["capability"]
        == "reasoning"
    )

    assert (
        autonomous_task.diagnosis["gap_type"]
        == "improvable"
    )

    assert (
        autonomous_task.diagnosis["why"]
        == task.why
    )

    assert (
        autonomous_task.diagnosis["expected_benefit"]
        == task.expected_benefit
    )

    assert (
        autonomous_task.diagnosis["risk"]
        == task.risk
    )

    assert (
        autonomous_task.diagnosis["dependencies"]
        == task.dependencies
    )

    assert (
        autonomous_task.diagnosis["files"]
        == task.files
    )

    assert (
        autonomous_task.diagnosis["implementation_plan"]
        == task.implementation_plan
    )

    assert (
        autonomous_task.diagnosis["test_plan"]
        == task.test_plan
    )

    assert (
        autonomous_task.diagnosis["rollback_plan"]
        == task.rollback_plan
    )


def test_development_task_adapter_rejects_unapproved_task():

    import pytest

    from backend.app.intelligence.development_planner import (
        DevelopmentTask,
    )
    from backend.app.intelligence.development_task_adapter import (
        development_task_adapter,
    )

    task = DevelopmentTask(
        title="Unapproved development",
        objective="Must not execute.",
        priority=0.8,
        status="proposed",
        evidence=[
            "chapter8-approval-test",
        ],
        capability="reasoning",
        gap_type="improvable",
        why="External capability is better.",
        expected_benefit="Improve reasoning.",
        risk=0.1,
        dependencies=[],
        files=[
            "backend/app/intelligence/example.py",
        ],
        implementation_plan=[
            "Modify the capability.",
        ],
        test_plan=[
            "Run regression tests.",
        ],
        rollback_plan=[
            "Restore previous implementation.",
        ],
    )

    with pytest.raises(ValueError, match="approved"):
        development_task_adapter.to_autonomous_task(
            task=task,
            working_directory="C:\\Projects\\QIP",
            source_code="example source",
            target_path=(
                "backend/app/intelligence/example.py"
            ),
            test_command="python -m pytest -q",
        )


def test_development_task_adapter_preserves_full_development_context():

    from backend.app.intelligence.development_planner import (
        DevelopmentTask,
    )
    from backend.app.intelligence.development_task_adapter import (
        development_task_adapter,
    )

    task = DevelopmentTask(
        title="Full context preservation",
        objective="Preserve the complete development plan.",
        priority=0.75,
        status="approved",
        evidence=[
            "research evidence",
            "gap evidence",
        ],
        capability="reasoning",
        gap_type="improvable",
        why="External reasoning quality is higher.",
        expected_benefit="Improve reasoning quality.",
        risk=0.2,
        dependencies=[
            "research validation",
            "regression coverage",
        ],
        files=[
            "backend/app/intelligence/reasoning.py",
            "tests/test_reasoning.py",
        ],
        implementation_plan=[
            "Inspect reasoning implementation.",
            "Implement minimal improvement.",
        ],
        test_plan=[
            "Run unit tests.",
            "Run regression tests.",
        ],
        rollback_plan=[
            "Restore previous implementation.",
            "Run regression tests.",
        ],
    )

    autonomous_task = (
        development_task_adapter.to_autonomous_task(
            task=task,
            working_directory="C:\\Projects\\QIP",
            source_code="reasoning source",
            target_path=(
                "backend/app/intelligence/reasoning.py"
            ),
            test_command="python -m pytest -q",
        )
    )

    diagnosis = autonomous_task.diagnosis

    assert diagnosis["title"] == task.title
    assert diagnosis["objective"] == task.objective
    assert diagnosis["capability"] == task.capability
    assert diagnosis["gap_type"] == task.gap_type
    assert diagnosis["why"] == task.why
    assert (
        diagnosis["expected_benefit"]
        == task.expected_benefit
    )
    assert diagnosis["priority"] == task.priority
    assert diagnosis["risk"] == task.risk
    assert (
        diagnosis["dependencies"]
        == task.dependencies
    )
    assert diagnosis["files"] == task.files
    assert (
        diagnosis["implementation_plan"]
        == task.implementation_plan
    )
    assert diagnosis["test_plan"] == task.test_plan
    assert (
        diagnosis["rollback_plan"]
        == task.rollback_plan
    )
    assert diagnosis["evidence"] == task.evidence


def test_development_task_enters_autonomous_queue_after_adaptation():

    from backend.app.intelligence.development_planner import (
        DevelopmentTask,
    )
    from backend.app.intelligence.development_task_adapter import (
        development_task_adapter,
    )
    from backend.app.intelligence.autonomous_task_queue import (
        AutonomousTaskQueue,
    )
    from backend.app.intelligence.autonomous_task_validator import (
        autonomous_task_validator,
    )

    task = DevelopmentTask(
        title="Queue integration",
        objective="Send approved development work to the autonomous queue.",
        priority=0.8,
        status="approved",
        evidence=["chapter8"],
        capability="reasoning",
        gap_type="improvable",
        why="External reasoning quality is higher.",
        expected_benefit="Improve reasoning quality.",
        risk=0.1,
        files=[
            "backend/app/intelligence/example.py",
        ],
        implementation_plan=[
            "Implement improvement.",
        ],
        test_plan=[
            "Run tests.",
        ],
        rollback_plan=[
            "Restore previous implementation.",
        ],
    )

    autonomous_task = (
        development_task_adapter.to_autonomous_task(
            task=task,
            working_directory="C:\\Projects\\QIP",
            source_code="example source",
            target_path=(
                "backend/app/intelligence/example.py"
            ),
            test_command="python -m pytest -q",
        )
    )

    assert autonomous_task_validator.is_valid(
        autonomous_task
    )

    queue = AutonomousTaskQueue()

    queue.add(
        autonomous_task
    )

    assert queue.size == 1
    assert queue.empty is False

    queued_task = queue.get_next()

    assert queued_task is autonomous_task
    assert queue.size == 0
    assert queue.empty is True


def test_autonomous_supervisor_processes_development_task_through_loop():

    from backend.app.intelligence.development_planner import (
        DevelopmentTask,
    )
    from backend.app.intelligence.development_task_adapter import (
        development_task_adapter,
    )
    from backend.app.intelligence.autonomous_task_queue import (
        AutonomousTaskQueue,
    )
    from backend.app.intelligence.autonomous_loop import (
        AutonomousLoop,
    )
    from backend.app.intelligence.autonomous_runner import (
        AutonomousRunResult,
    )

    class FakeRunner:

        def __init__(self):
            self.calls = []

        def run(
            self,
            task,
            provider_name="lmstudio",
        ):
            self.calls.append(
                (
                    task,
                    provider_name,
                )
            )

            return AutonomousRunResult(
                success=True,
                status="completed",
            )

    development_task = DevelopmentTask(
        title="Supervisor integration",
        objective="Process an approved development task.",
        priority=0.8,
        status="approved",
        evidence=["chapter8-supervisor"],
        capability="reasoning",
        gap_type="improvable",
        why="External reasoning quality is higher.",
        expected_benefit="Improve reasoning quality.",
        risk=0.1,
        dependencies=[],
        files=[
            "backend/app/intelligence/example.py",
        ],
        implementation_plan=[
            "Implement improvement.",
        ],
        test_plan=[
            "Run tests.",
        ],
        rollback_plan=[
            "Restore previous implementation.",
        ],
    )

    autonomous_task = (
        development_task_adapter.to_autonomous_task(
            task=development_task,
            working_directory="C:\\Projects\\QIP",
            source_code="example source",
            target_path=(
                "backend/app/intelligence/example.py"
            ),
            test_command="python -m pytest -q",
        )
    )

    queue = AutonomousTaskQueue()

    queue.add(
        autonomous_task
    )

    fake_runner = FakeRunner()

    loop = AutonomousLoop(
        runner=fake_runner,
    )

    result = loop.run(
        task_source=queue,
        provider_name="lmstudio",
    )

    assert result.success is True
    assert result.status == "completed"
    assert result.tasks_processed == 1
    assert result.tasks_completed == 1
    assert result.tasks_failed == 0

    assert len(fake_runner.calls) == 1

    executed_task, provider_name = (
        fake_runner.calls[0]
    )

    assert executed_task is autonomous_task
    assert provider_name == "lmstudio"


def test_development_task_reaches_autonomous_supervisor():

    from backend.app.intelligence.development_planner import (
        DevelopmentTask,
    )
    from backend.app.intelligence.development_task_adapter import (
        development_task_adapter,
    )
    from backend.app.intelligence.autonomous_task_queue import (
        AutonomousTaskQueue,
    )
    from backend.app.intelligence.autonomous_supervisor import (
        AutonomousSupervisor,
    )
    from backend.app.intelligence.autonomous_loop import (
        AutonomousLoopResult,
    )


    class FakeLoop:

        def __init__(self):
            self.calls = []

        def run(
            self,
            task_source,
            provider_name="lmstudio",
        ):
            task = task_source()

            self.calls.append(
                (
                    task,
                    provider_name,
                )
            )

            return AutonomousLoopResult(
                success=True,
                status="completed",
                tasks_completed=1,
                tasks_failed=0,
                tasks_processed=1,
            )


    class FakeProducer:

        def __init__(self):
            self.created = []
            self.enqueued = []

        def create_repair_task(
            self,
            **kwargs,
        ):
            self.created.append(kwargs)
            return None

        def enqueue(
            self,
            queue,
            task,
        ):
            self.enqueued.append(
                (
                    queue,
                    task,
                )
            )


    development_task = DevelopmentTask(
        title="Supervisor development integration",
        objective=(
            "Process an approved development task "
            "through the autonomous supervisor."
        ),
        priority=0.8,
        status="approved",
        evidence=[
            "chapter8-supervisor",
        ],
        capability="reasoning",
        gap_type="improvable",
        why="External reasoning quality is higher.",
        expected_benefit=(
            "Improve reasoning quality."
        ),
        risk=0.1,
        dependencies=[],
        files=[
            "backend/app/intelligence/example.py",
        ],
        implementation_plan=[
            "Implement improvement.",
        ],
        test_plan=[
            "Run tests.",
        ],
        rollback_plan=[
            "Restore previous implementation.",
        ],
    )


    autonomous_task = (
        development_task_adapter.to_autonomous_task(
            task=development_task,
            working_directory="C:\\Projects\\QIP",
            source_code="example source",
            target_path=(
                "backend/app/intelligence/example.py"
            ),
            test_command="python -m pytest -q",
        )
    )


    queue = AutonomousTaskQueue()

    queue.add(
        autonomous_task
    )


    fake_loop = FakeLoop()
    fake_producer = FakeProducer()

    supervisor = AutonomousSupervisor(
        loop=fake_loop,
        producer=fake_producer,
    )


    result = supervisor.run(
        queue=queue,
        provider_name="lmstudio",
    )


    assert result.success is True
    assert result.status == "completed"
    assert result.cycles == 1
    assert result.tasks_completed == 1
    assert result.tasks_failed == 0
    assert result.retries_created == 0

    assert len(fake_loop.calls) == 1

    executed_task, provider_name = (
        fake_loop.calls[0]
    )

    assert executed_task is autonomous_task
    assert provider_name == "lmstudio"

    assert queue.empty is True


def test_autonomous_supervisor_creates_bounded_retry():

    from backend.app.intelligence.development_planner import (
        DevelopmentTask,
    )
    from backend.app.intelligence.development_task_adapter import (
        development_task_adapter,
    )
    from backend.app.intelligence.autonomous_task_queue import (
        AutonomousTaskQueue,
    )
    from backend.app.intelligence.autonomous_supervisor import (
        AutonomousSupervisor,
    )
    from backend.app.intelligence.autonomous_loop import (
        AutonomousLoopResult,
    )
    from backend.app.intelligence.autonomous_runner import (
        AutonomousRunResult,
    )


    class FakeLoop:

        def __init__(self):
            self.calls = 0

        def run(
            self,
            task_source,
            provider_name="lmstudio",
        ):
            task = task_source()

            self.calls += 1

            return AutonomousLoopResult(
                success=False,
                status="completed",
                tasks_completed=0,
                tasks_failed=1,
                tasks_processed=1,
                last_result=AutonomousRunResult(
                    success=False,
                    status="failed",
                    repair=None,
                ),
            )


    class FakeProducer:

        def __init__(self):
            self.created = []
            self.enqueued = []

        def create_repair_task(
            self,
            **kwargs,
        ):
            self.created.append(kwargs)

            return kwargs["task"] if "task" in kwargs else (
                autonomous_task
            )

        def enqueue(
            self,
            queue,
            task,
        ):
            self.enqueued.append(
                task
            )

            queue.add(task)


    development_task = DevelopmentTask(
        title="Bounded retry test",
        objective="Test bounded autonomous retry.",
        priority=0.8,
        status="approved",
        evidence=[
            "chapter8-retry",
        ],
        capability="reasoning",
        gap_type="improvable",
        why="External reasoning quality is higher.",
        expected_benefit="Improve reasoning quality.",
        risk=0.1,
        dependencies=[],
        files=[
            "backend/app/intelligence/example.py",
        ],
        implementation_plan=[
            "Implement improvement.",
        ],
        test_plan=[
            "Run tests.",
        ],
        rollback_plan=[
            "Restore previous implementation.",
        ],
    )


    autonomous_task = (
        development_task_adapter.to_autonomous_task(
            task=development_task,
            working_directory="C:\\Projects\\QIP",
            source_code="example source",
            target_path=(
                "backend/app/intelligence/example.py"
            ),
            test_command="python -m pytest -q",
        )
    )


    queue = AutonomousTaskQueue()

    queue.add(
        autonomous_task
    )


    fake_loop = FakeLoop()
    fake_producer = FakeProducer()

    supervisor = AutonomousSupervisor(
        loop=fake_loop,
        producer=fake_producer,
    )


    result = supervisor.run(
        queue=queue,
        provider_name="lmstudio",
        max_cycles=2,
        max_retries_per_task=1,
    )


    assert result.success is True
    assert result.status == "completed"

    assert result.tasks_failed == 2

    assert result.retries_created == 1

    assert fake_loop.calls == 2

    assert len(fake_producer.enqueued) == 1


def test_autonomous_supervisor_stops_retry_after_limit():

    from backend.app.intelligence.development_planner import (
        DevelopmentTask,
    )
    from backend.app.intelligence.development_task_adapter import (
        development_task_adapter,
    )
    from backend.app.intelligence.autonomous_task_queue import (
        AutonomousTaskQueue,
    )
    from backend.app.intelligence.autonomous_supervisor import (
        AutonomousSupervisor,
    )
    from backend.app.intelligence.autonomous_loop import (
        AutonomousLoopResult,
    )
    from backend.app.intelligence.autonomous_runner import (
        AutonomousRunResult,
    )


    class FakeLoop:

        def __init__(self):
            self.calls = 0

        def run(
            self,
            task_source,
            provider_name="lmstudio",
        ):
            task = task_source()

            self.calls += 1

            return AutonomousLoopResult(
                success=False,
                status="completed",
                tasks_completed=0,
                tasks_failed=1,
                tasks_processed=1,
                last_result=AutonomousRunResult(
                    success=False,
                    status="failed",
                    repair=None,
                ),
            )


    class FakeProducer:

        def __init__(self):
            self.created = []
            self.enqueued = []

        def create_repair_task(
            self,
            **kwargs,
        ):
            self.created.append(kwargs)

            return autonomous_task

        def enqueue(
            self,
            queue,
            task,
        ):
            self.enqueued.append(task)

            queue.add(task)


    development_task = DevelopmentTask(
        title="Retry limit test",
        objective="Verify that retry cannot become infinite.",
        priority=0.8,
        status="approved",
        evidence=[
            "chapter8-retry-limit",
        ],
        capability="reasoning",
        gap_type="improvable",
        why="External reasoning quality is higher.",
        expected_benefit="Improve reasoning quality.",
        risk=0.1,
        dependencies=[],
        files=[
            "backend/app/intelligence/example.py",
        ],
        implementation_plan=[
            "Implement improvement.",
        ],
        test_plan=[
            "Run tests.",
        ],
        rollback_plan=[
            "Restore previous implementation.",
        ],
    )


    autonomous_task = (
        development_task_adapter.to_autonomous_task(
            task=development_task,
            working_directory="C:\\Projects\\QIP",
            source_code="example source",
            target_path=(
                "backend/app/intelligence/example.py"
            ),
            test_command="python -m pytest -q",
        )
    )


    queue = AutonomousTaskQueue()

    queue.add(
        autonomous_task
    )


    fake_loop = FakeLoop()
    fake_producer = FakeProducer()

    supervisor = AutonomousSupervisor(
        loop=fake_loop,
        producer=fake_producer,
    )


    result = supervisor.run(
        queue=queue,
        provider_name="lmstudio",
        max_cycles=10,
        max_retries_per_task=1,
    )


    assert result.status == "completed"

    assert result.retries_created == 1

    assert fake_loop.calls == 2

    assert len(fake_producer.created) == 1

    assert len(fake_producer.enqueued) == 1

    assert queue.empty is True


def test_autonomous_supervisor_isolates_failed_task_from_next_task():

    from backend.app.intelligence.autonomous_task import (
        AutonomousTask,
    )
    from backend.app.intelligence.autonomous_task_queue import (
        AutonomousTaskQueue,
    )
    from backend.app.intelligence.autonomous_supervisor import (
        AutonomousSupervisor,
    )
    from backend.app.intelligence.autonomous_loop import (
        AutonomousLoopResult,
    )
    from backend.app.intelligence.autonomous_runner import (
        AutonomousRunResult,
    )


    class FakeLoop:

        def __init__(self):
            self.calls = []

        def run(
            self,
            task_source,
            provider_name="lmstudio",
        ):
            task = task_source()

            self.calls.append(task)

            if task.target_path.endswith(
                "failed.py"
            ):
                return AutonomousLoopResult(
                    success=False,
                    status="completed",
                    tasks_completed=0,
                    tasks_failed=1,
                    tasks_processed=1,
                    last_result=AutonomousRunResult(
                        success=False,
                        status="failed",
                        repair=None,
                    ),
                )

            return AutonomousLoopResult(
                success=True,
                status="completed",
                tasks_completed=1,
                tasks_failed=0,
                tasks_processed=1,
                last_result=AutonomousRunResult(
                    success=True,
                    status="completed",
                    repair=None,
                ),
            )


    class FakeProducer:

        def __init__(self):
            self.created = []
            self.enqueued = []

        def create_repair_task(
            self,
            **kwargs,
        ):
            self.created.append(kwargs)

            return None

        def enqueue(
            self,
            queue,
            task,
        ):
            self.enqueued.append(task)


    failed_task = AutonomousTask(
        working_directory="C:\\Projects\\QIP",
        source_code="failed source",
        diagnosis={
            "capability": "failure-test",
        },
        target_path=(
            "backend/app/intelligence/failed.py"
        ),
        prompt="Fail this task.",
        test_command="python -m pytest -q",
        max_attempts=1,
        experience_context="",
    )


    successful_task = AutonomousTask(
        working_directory="C:\\Projects\\QIP",
        source_code="successful source",
        diagnosis={
            "capability": "success-test",
        },
        target_path=(
            "backend/app/intelligence/success.py"
        ),
        prompt="Complete this task.",
        test_command="python -m pytest -q",
        max_attempts=1,
        experience_context="",
    )


    queue = AutonomousTaskQueue()

    queue.add(failed_task)
    queue.add(successful_task)


    fake_loop = FakeLoop()
    fake_producer = FakeProducer()

    supervisor = AutonomousSupervisor(
        loop=fake_loop,
        producer=fake_producer,
    )


    result = supervisor.run(
        queue=queue,
        provider_name="lmstudio",
        max_cycles=10,
        max_retries_per_task=0,
    )


    assert result.success is True
    assert result.status == "completed"

    assert result.tasks_failed == 1
    assert result.tasks_completed == 1

    assert result.cycles == 2

    assert len(fake_loop.calls) == 2

    assert (
        fake_loop.calls[0]
        is failed_task
    )

    assert (
        fake_loop.calls[1]
        is successful_task
    )

    assert queue.empty is True


def test_autonomous_supervisor_isolates_failed_task_from_next_task():

    from backend.app.intelligence.autonomous_task import (
        AutonomousTask,
    )
    from backend.app.intelligence.autonomous_task_queue import (
        AutonomousTaskQueue,
    )
    from backend.app.intelligence.autonomous_supervisor import (
        AutonomousSupervisor,
    )
    from backend.app.intelligence.autonomous_loop import (
        AutonomousLoopResult,
    )
    from backend.app.intelligence.autonomous_runner import (
        AutonomousRunResult,
    )


    class FakeLoop:

        def __init__(self):
            self.calls = []

        def run(
            self,
            task_source,
            provider_name="lmstudio",
        ):
            task = task_source()

            self.calls.append(task)

            if task.target_path.endswith(
                "failed.py"
            ):
                return AutonomousLoopResult(
                    success=False,
                    status="completed",
                    tasks_completed=0,
                    tasks_failed=1,
                    tasks_processed=1,
                    last_result=AutonomousRunResult(
                        success=False,
                        status="failed",
                        repair=None,
                    ),
                )

            return AutonomousLoopResult(
                success=True,
                status="completed",
                tasks_completed=1,
                tasks_failed=0,
                tasks_processed=1,
                last_result=AutonomousRunResult(
                    success=True,
                    status="completed",
                    repair=None,
                ),
            )


    class FakeProducer:

        def __init__(self):
            self.created = []
            self.enqueued = []

        def create_repair_task(
            self,
            **kwargs,
        ):
            self.created.append(kwargs)

            return None

        def enqueue(
            self,
            queue,
            task,
        ):
            self.enqueued.append(task)


    failed_task = AutonomousTask(
        working_directory="C:\\Projects\\QIP",
        source_code="failed source",
        diagnosis={
            "capability": "failure-test",
        },
        target_path=(
            "backend/app/intelligence/failed.py"
        ),
        prompt="Fail this task.",
        test_command="python -m pytest -q",
        max_attempts=1,
        experience_context="",
    )


    successful_task = AutonomousTask(
        working_directory="C:\\Projects\\QIP",
        source_code="successful source",
        diagnosis={
            "capability": "success-test",
        },
        target_path=(
            "backend/app/intelligence/success.py"
        ),
        prompt="Complete this task.",
        test_command="python -m pytest -q",
        max_attempts=1,
        experience_context="",
    )


    queue = AutonomousTaskQueue()

    queue.add(failed_task)
    queue.add(successful_task)


    fake_loop = FakeLoop()
    fake_producer = FakeProducer()

    supervisor = AutonomousSupervisor(
        loop=fake_loop,
        producer=fake_producer,
    )


    result = supervisor.run(
        queue=queue,
        provider_name="lmstudio",
        max_cycles=10,
        max_retries_per_task=0,
    )


    assert result.success is True
    assert result.status == "completed"

    assert result.tasks_failed == 1
    assert result.tasks_completed == 1

    assert result.cycles == 2

    assert len(fake_loop.calls) == 2

    assert (
        fake_loop.calls[0]
        is failed_task
    )

    assert (
        fake_loop.calls[1]
        is successful_task
    )

    assert queue.empty is True

