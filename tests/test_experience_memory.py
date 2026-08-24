from backend.app.memory.experience_memory import (
    experience_memory,
)


def test_experience_memory_saves_and_loads():

    experience_id = experience_memory.save(
        error_type="NameError",
        error_message=(
            "name 'undefined_variable' "
            "is not defined"
        ),
        diagnosis={
            "error_type": "NameError",
            "line": 7,
            "message": (
                "name 'undefined_variable' "
                "is not defined"
            ),
        },
        target_path="broken.py",
        attempts=2,
        failed_patches=[
            {
                "path": "broken.py",
                "line": 7,
                "content": (
                    "print(undefined_variable)"
                ),
            }
        ],
        successful_patch={
            "path": "broken.py",
            "line": 7,
            "content": "print(42)",
        },
        test_output="42",
    )

    assert experience_id > 0

    record = experience_memory.get(
        experience_id,
    )

    assert record is not None
    assert record.error_type == "NameError"
    assert record.target_path == "broken.py"
    assert record.attempts == 2


def test_experience_memory_finds_similar_errors():

    records = experience_memory.find_similar(
        error_type="NameError",
        error_message=(
            "name 'undefined_variable' "
            "is not defined"
        ),
        limit=5,
    )

    assert records

    assert any(
        record.error_type == "NameError"
        for record in records
    )


def test_experience_memory_persists():

    experience_id = experience_memory.save(
        error_type="TypeError",
        error_message="bad operand",
        diagnosis={
            "error_type": "TypeError",
            "line": 2,
        },
        target_path="calculator.py",
        attempts=1,
        failed_patches=[],
        successful_patch={
            "path": "calculator.py",
            "line": 2,
            "content": "result = value + 5",
        },
        test_output="15",
    )

    record = experience_memory.get(
        experience_id,
    )

    assert record is not None
    assert record.error_type == "TypeError"
    assert record.successful_patch is not None
