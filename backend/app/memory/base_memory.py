from abc import ABC, abstractmethod
from typing import Any


class BaseMemory(ABC):
    """
    Base interface for all QIP memory types.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def save(
        self,
        key: str,
        value: Any,
    ) -> None:
        pass

    @abstractmethod
    def load(
        self,
        key: str,
    ) -> Any:
        pass

    @abstractmethod
    def delete(
        self,
        key: str,
    ) -> None:
        pass

    @abstractmethod
    def clear(self) -> None:
        pass