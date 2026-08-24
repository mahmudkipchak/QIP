from abc import ABC, abstractmethod
from typing import Any


class BaseAgent(ABC):
    """
    Base class for all QIP agents.

    Every agent works with the shared
    ExecutionContext.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        pass

    @abstractmethod
    def can_handle(
        self,
        prompt: str,
    ) -> bool:
        pass

    # -------------------------
    # Pipeline
    # -------------------------

    def prepare(
        self,
        context,
    ):
        return context

    def process(
        self,
        context,
    ):
        return context

    def finalize(
        self,
        context,
    ):
        return context

    # -------------------------

    @abstractmethod
    def execute(
        self,
        prompt: str,
        **kwargs: Any,
    ) -> Any:
        pass

    def handle(
        self,
        prompt: str,
        **kwargs: Any,
    ) -> Any:
        return self.execute(
            prompt,
            **kwargs,
        )