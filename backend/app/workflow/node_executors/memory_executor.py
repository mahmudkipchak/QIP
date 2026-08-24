from copy import deepcopy

from backend.app.memory.memory_manager import memory_manager

from backend.app.workflow.node_executors.base_executor import (
    BaseNodeExecutor,
)


class MemoryExecutor(BaseNodeExecutor):
    """
    Loads conversation history into the execution context.
    """

    CONVERSATION_ID = "default"

    @property
    def node_type(self) -> str:
        return "memory"

    def execute(
        self,
        node,
        context,
    ):

        context.history = deepcopy(
            memory_manager.get_messages(
                self.CONVERSATION_ID,
            )
        )

        return context


memory_executor = MemoryExecutor()
