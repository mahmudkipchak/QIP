from backend.app.workflow.workflow_node import WorkflowNode


class Workflow:
    """
    Directed workflow graph.
    """

    def __init__(self):

        self.nodes: list[WorkflowNode] = []

    def add_node(
        self,
        node: WorkflowNode,
    ):

        self.nodes.append(node)

    def get_node(
        self,
        node_id: str,
    ) -> WorkflowNode | None:

        for node in self.nodes:

            if node.id == node_id:
                return node

        return None

    def roots(
        self,
    ) -> list[WorkflowNode]:

        return [
            node
            for node in self.nodes
            if not node.depends_on
        ]

    def __iter__(
        self,
    ):

        return iter(
            self.nodes,
        )

    def __len__(
        self,
    ):

        return len(
            self.nodes,
        )