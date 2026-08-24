from typing import Any

from backend.app.memory.base_memory import BaseMemory


class ConversationMemory(BaseMemory):
    """
    Stores conversation history.
    """

    def __init__(self):
        self._messages: dict[str, list[Any]] = {}

    @property
    def name(self) -> str:
        return "conversation"

    def save(
        self,
        key: str,
        value: Any,
    ) -> None:

        self._messages.setdefault(
            key,
            [],
        ).append(value)

    def load(
        self,
        key: str,
    ) -> Any:

        return self._messages.get(
            key,
            [],
        )

    def delete(
        self,
        key: str,
    ) -> None:

        self._messages.pop(
            key,
            None,
        )

    def clear(self) -> None:

        self._messages.clear()


conversation_memory = ConversationMemory()