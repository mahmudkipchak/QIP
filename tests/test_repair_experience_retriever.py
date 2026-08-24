from backend.app.intelligence.repair_experience_retriever import (
    repair_experience_retriever,
)
from backend.app.memory.experience_memory import (
    experience_memory,
)


def test_retriever_finds_previous_successful_repair():

    experience_id = experience_memory.save(
        error_type="RetrieverTypeError",
        error_message="int and str cannot be added",
        diagnosis={
            "error_type": "RetrieverTypeError",
            "line": 2,
            "message": "int and str cannot be added",
        },
        target_path="calculator.py",
        attempts=2,
        failed_patches=[
            {
                "path": "calculator.py",
                "line": 2,
                "content": "result = value + '5'",
            }
        ],
        successful_patch={
            "path": "calculator.py",
            "line": 2,
            "content": "result = value + 5",
        },
        test_output="15",
    )

    results = repair_experience_retriever.retrieve(
        diagnosis={
            "error_type": "RetrieverTypeError",
            "message": "int and str cannot be added",
        },
        limit=3,
    )

    assert results

    match = next(
        (
            item
            for item in results
            if item["id"] == experience_id
        ),
        None,
    )

    assert match is not None

    assert (
        match["successful_patch"]["content"]
        == "result = value + 5"
    )

    assert (
        match["failed_patches"][0]["content"]
        == "result = value + '5'"
    )


def test_retriever_builds_context():

    experience_memory.save(
        error_type="RetrieverNameError",
        error_message="undefined variable",
        diagnosis={
            "error_type": "RetrieverNameError",
            "line": 7,
        },
        target_path="broken.py",
        attempts=1,
        failed_patches=[],
        successful_patch={
            "path": "broken.py",
            "line": 7,
            "content": "print(42)",
        },
        test_output="42",
    )

    context = (
        repair_experience_retriever.build_context(
            diagnosis={
                "error_type": "RetrieverNameError",
                "message": "undefined variable",
            }
        )
    )

    assert context

    assert "RetrieverNameError" in context
    assert "print(42)" in context


def test_retriever_returns_empty_for_unknown_error():

    results = repair_experience_retriever.retrieve(
        diagnosis={
            "error_type": "CompletelyUnknownError",
            "message": "something unique",
        }
    )

    assert results == []
