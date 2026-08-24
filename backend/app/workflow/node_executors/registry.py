class NodeExecutorRegistry:
    """
    Stores node executors by node type.
    """

    def __init__(self):
        self._executors = {}

    def register(self, executor):
        self._executors[executor.node_type] = executor

    def get(self, node_type):
        return self._executors[node_type]

    def exists(self, node_type):
        return node_type in self._executors

    def clear(self):
        self._executors.clear()

    def list(self):
        return list(self._executors.keys())


node_executor_registry = NodeExecutorRegistry()