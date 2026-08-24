from backend.app.workflow.node_executors.registry import (
    node_executor_registry,
)

from backend.app.workflow.node_executors.agent_executor import (
    agent_executor,
)

from backend.app.workflow.node_executors.knowledge_executor import (
    knowledge_executor,
)

from backend.app.workflow.node_executors.memory_executor import (
    memory_executor,
)

from backend.app.workflow.node_executors.tool_executor import (
    tool_executor,
)


def register_node_executors():

    node_executor_registry.clear()

    node_executor_registry.register(
        knowledge_executor,
    )

    node_executor_registry.register(
        memory_executor,
    )

    node_executor_registry.register(
        agent_executor,
    )

    node_executor_registry.register(
        tool_executor,
    )