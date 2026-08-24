class AutonomousController:
    """
    Global control switch for QIP autonomous execution.

    The controller starts in the running state.
    Calling stop() immediately requests autonomous execution
    to stop.

    The state is intentionally simple and deterministic.
    """

    def __init__(self):
        self._running = True

    @property
    def running(self) -> bool:
        return self._running

    @property
    def stopped(self) -> bool:
        return not self._running

    def start(self) -> None:
        self._running = True

    def stop(self) -> None:
        self._running = False

    def check(self) -> None:
        """
        Raise when autonomous execution has been stopped.
        """

        if not self._running:
            raise RuntimeError(
                "Autonomous execution has been stopped."
            )


autonomous_controller = AutonomousController()
