from backend.app.intelligence.autonomous_task_producer import (
    autonomous_task_producer,
)

from backend.app.memory.experience_memory import (
    experience_memory,
)


def test_producer_automatically_uses_previous_experience():

    experience_memory.save(
        error_type="ProducerExperienceTypeError",
        error_message="int and str cannot be added",
        diagnosis={
            "error_type": "ProducerExperienceTypeError",
            "line": 2,
            "message": "int and str cannot be added",
        },
        target_path="broken.py",
        attempts=1,
        failed_patches=[],
        successful_patch={
            "path": "broken.py",
            "line": 2,
            "content": "result = value + 5",
        },
        test_output="15",
    )

    task = (
        autonomous_task_producer
        .create_repair_task(
            working_directory=".",
            source_code=(
                "value = 10\n"
                "result = value + '5'\n"
                "print(result)\n"
            ),
            diagnosis={
                "error_type": "ProducerExperienceTypeError",
                "line": 2,
                "message": "int and str cannot be added",
            },
            target_path="broken.py",
            prompt="Repair the TypeError.",
            test_command="python broken.py",
        )
    )

    assert task.experience_context

    assert (
        "ProducerExperienceTypeError"
        in task.experience_context
    )

    assert (
        "result = value + 5"
        in task.experience_context
    )
