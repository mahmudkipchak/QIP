from backend.app.agents.register import register_agents
from backend.app.providers.register import register_providers
from backend.app.tools.register import register_tools
from backend.app.workflow.node_executors.register import register_node_executors


class Kernel:
    """
    Central kernel of QIP.

    Responsible for booting all platform components.
    """

    def __init__(self):
        self.name = "QIP Kernel"
        self.version = "0.1.0"
        self.status = "offline"
        self.started = False

    def start(self):

        if self.started:
            return

        register_providers()
        register_agents()
        register_tools()
        register_node_executors()

        self.started = True
        self.status = "online"

    def stop(self):
        self.started = False
        self.status = "offline"

    def info(self):
        return {
            "kernel": self.name,
            "version": self.version,
            "status": self.status,
        }


kernel = Kernel()
