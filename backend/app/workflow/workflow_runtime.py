from backend.app.workflow.workflow import Workflow
from backend.app.workflow.workflow_node import WorkflowNode


class WorkflowRuntime:
    """
    Runtime state of a workflow.
    """

    def __init__(
        self,
        workflow: Workflow,
    ):

        self.workflow = workflow

        self.pending = {
            node.id: node
            for node in workflow
        }

        self.running = {}

        self.completed = {}

        self.failed = {}

    def ready(
        self,
    ) -> list[WorkflowNode]:

        ready = []

        for node in self.pending.values():

            if all(
                dependency in self.completed
                for dependency in node.depends_on
            ):
                ready.append(node)

        return ready

    def start(
        self,
        node_id: str,
    ):

        node = self.pending.pop(node_id)

        self.running[node_id] = node

    def finish(
        self,
        node_id: str,
    ):

        node = self.running.pop(node_id)

        self.completed[node_id] = node

    def fail(
        self,
        node_id: str,
    ):

        node = self.running.pop(node_id)

        self.failed[node_id] = node

    def done(
        self,
    ) -> bool:

        return (
            not self.pending
            and not self.running
        )