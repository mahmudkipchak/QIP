from abc import ABC, abstractmethod


class BaseNodeExecutor(ABC):
    """
    Base class for all workflow node executors.
    """

    @property
    @abstractmethod
    def node_type(self) -> str:
        pass

    @abstractmethod
    def execute(
        self,
        node,
        context,
    ):
        pass