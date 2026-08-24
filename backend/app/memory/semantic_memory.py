from typing import Any

from backend.app.memory.base_memory import BaseMemory


class SemanticMemory(BaseMemory):
    """
    Semantic memory.
    Placeholder for future vector search (RAG).
    """

    def __init__(self):
        self._memory: dict[str, Any] = {}

    @property
    def name(self) -> str:
        return "semantic"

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


semantic_memory = SemanticMemory()