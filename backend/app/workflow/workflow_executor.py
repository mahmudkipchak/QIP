from backend.app.events.event import Event
from backend.app.events.event_bus import event_bus

from backend.app.workflow.node_executor import node_executor


class WorkflowExecutor:
    """
    Executes WorkflowRuntime.
    """

    def execute(
        self,
        runtime,
        context,
    ):

        event_bus.publish(

            Event(
                "workflow.started",
            )

        )

        while not runtime.done():

            ready = runtime.ready()

            if not ready:
                break

            node = ready[0]

            runtime.start(
                node.id,
            )

            event_bus.publish(

                Event(
                    "node.started",
                    {
                        "node": node.id,
                    },
                )

            )

            context = node_executor.execute(
                node,
                context,
            )

            runtime.finish(
                node.id,
            )

            event_bus.publish(

                Event(
                    "node.finished",
                    {
                        "node": node.id,
                    },
                )

            )

        event_bus.publish(

            Event(
                "workflow.finished",
            )

        )

        return context


workflow_executor = WorkflowExecutor()