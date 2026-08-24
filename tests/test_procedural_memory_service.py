from backend.app.memory.procedural_memory import procedural_memory


def test_procedural_memory_service():

    skill = procedural_memory.create_skill(
        name="__pytest_service_skill__",
        description="Service test skill",
        domain="testing",
        confidence=0.9,
        importance=0.8,
    )

    try:
        assert skill.id is not None
        assert skill.name == "__pytest_service_skill__"

        loaded = procedural_memory.get_skill(skill.id)
        assert loaded.name == "__pytest_service_skill__"

        procedure = procedural_memory.create_procedure(
            skill_id=skill.id,
            name="__pytest_service_procedure__",
            purpose="Test service",
            preconditions="Ready",
            expected_result="Success",
            failure_conditions="Failure",
        )

        try:
            assert procedure.id is not None
            assert procedure.skill_id == skill.id

            procedural_memory.add_step(
                procedure.id,
                1,
                "First step",
                "First success",
                "First failure",
            )

            procedural_memory.add_step(
                procedure.id,
                2,
                "Second step",
                "Second success",
                "Second failure",
            )

            steps = procedural_memory.get_steps(
                procedure.id
            )

            assert len(steps) == 2
            assert steps[0].step_order == 1
            assert steps[1].step_order == 2

            procedures = procedural_memory.list_procedures(
                skill.id
            )

            assert any(
                p.id == procedure.id
                for p in procedures
            )

        finally:
            assert procedural_memory.delete_procedure(
                procedure.id
            ) is True

            assert procedural_memory.get_procedure(
                procedure.id
            ) is None

    finally:
        assert procedural_memory.delete_skill(
            skill.id
        ) is True

        assert procedural_memory.get_skill(
            skill.id
        ) is None
