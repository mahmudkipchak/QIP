from typing import Any

from backend.app.memory.base_memory import BaseMemory


class LongTermMemory(BaseMemory):
    """
    Persistent memory.
    Temporary in-memory implementation.

    Later this will use SQLite/PostgreSQL.
    """

    def __init__(self):
        self._memory: dict[str, Any] = {}

    @property
    def name(self) -> str:
        return "long_term"

    def save(
        self,
        key: str,
        value: Any,
    ) -> None:

        self._memory[key] = value

    def load(
        self,
        key: str,
    ) -> Any:

        return self._memory.get(key)

    def delete(
        self,
        key: str,
    ) -> None:

        self._memory.pop(key, None)

    def clear(
        self,
    ) -> None:

        self._memory.clear()


long_term_memory = LongTermMemory()