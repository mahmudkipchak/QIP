from typing import Any

from backend.app.memory.base_memory import BaseMemory


class ShortTermMemory(BaseMemory):
    """
    Stores temporary conversation context.
    """

    def __init__(self):
        self._memory: dict[str, Any] = {}

    @property
    def name(self) -> str:
        return "short_term"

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

    def clear(self) -> None:
        self._memory.clear()


short_term_memory = ShortTermMemory()