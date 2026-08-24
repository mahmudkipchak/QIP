from collections import defaultdict

from backend.app.events.event import Event


class EventBus:
    """
    Runtime event dispatcher.
    """

    def __init__(self):

        self._listeners = defaultdict(list)

    def subscribe(
        self,
        event: str,
        listener,
    ):

        self._listeners[event].append(
            listener,
        )

    def publish(
        self,
        event: Event,
    ):

        for listener in self._listeners[
            event.name
        ]:

            listener(event)


event_bus = EventBus()