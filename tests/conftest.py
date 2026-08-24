import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.memory.database import Base
from backend.app.models.memory_model import MemoryRecord
from backend.app.models.procedural_memory_model import Skill, Procedure, ProcedureStep
import backend.app.memory.memory_manager as memory_manager_module
import backend.app.memory.brain_memory_store as brain_memory_store_module


@pytest.fixture(autouse=True)
def isolated_performance_database(
    request,
    tmp_path,
    monkeypatch,
):
    """
    Give performance-related tests an isolated SQLite database.

    Production qip_memory.db is never modified by these tests.

    The database is shared for the duration of one test, so
    persistence inside a single test continues to work.
    """

    test_name = request.node.fspath.basename

    performance_tests = {
        "test_provider_performance.py",
        "test_performance_recorder.py",
        "test_learning_loop.py",
        "test_provider_selector_performance.py",
        "test_executor_performance_integration.py",
    }

    if test_name not in performance_tests:
        yield
        return

    database_path = (
        tmp_path
        / "qip_test_performance.db"
    )

    engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={
            "check_same_thread": False,
        },
    )

    Base.metadata.create_all(
        bind=engine,
    )

    TestSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    monkeypatch.setattr(
        memory_manager_module,
        "SessionLocal",
        TestSessionLocal,
    )

    monkeypatch.setattr(
        brain_memory_store_module,
        "SessionLocal",
        TestSessionLocal,
    )

    yield

    engine.dispose()





