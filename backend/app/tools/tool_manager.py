class ToolManager:
    """
    Central registry for all QIP tools.
    """

    def __init__(self):
        self._tools = {}

    def register(self, tool):
        self._tools[tool.name] = tool

    def unregister(self, name: str):
        self._tools.pop(name, None)

    def clear(self):
        self._tools.clear()

    def get(self, name: str):
        if name not in self._tools:
            raise ValueError(
                f"Tool '{name}' is not registered."
            )

        return self._tools[name]

    def exists(self, name: str):
        return name in self._tools

    def list(self):
        return sorted(self._tools.keys())


tool_manager = ToolManager()