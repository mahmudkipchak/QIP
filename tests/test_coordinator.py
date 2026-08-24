from backend.app.core.kernel import kernel
from backend.app.orchestrator.coordinator import coordinator


def test_simple_request():

    kernel.start()

    result = coordinator.execute(
        "Hello"
    )

    assert result is not None


def test_python_request():

    kernel.start()

    result = coordinator.execute(
        "python print(2+2)"
    )

    assert result is not None

    response = str(result).lower()

    assert "4" in response


def test_calculator_request():

    kernel.start()

    result = coordinator.execute(
        "calculate 15*15"
    )

    assert result is not None

    response = str(result)

    assert "225" in response


def test_git_request():

    kernel.start()

    result = coordinator.execute(
        "git status"
    )

    assert result is not None


def test_memory_request():

    kernel.start()

    coordinator.execute(
        "My name is Mahmud."
    )

    result = coordinator.execute(
        "What is my name?"
    )

    assert result is not None

    response = str(result).lower()

    assert "mahmud" in response


def test_knowledge_request():

    kernel.start()

    result = coordinator.execute(
        "What is QIP?"
    )

    assert result is not None

    response = str(result).lower()

    assert "qip" in response