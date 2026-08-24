import pytest

from backend.app.intelligence.autonomous_controller import (
    AutonomousController,
)


def test_controller_starts_running():

    controller = AutonomousController()

    assert controller.running is True
    assert controller.stopped is False


def test_controller_stop():

    controller = AutonomousController()

    controller.stop()

    assert controller.running is False
    assert controller.stopped is True

    with pytest.raises(RuntimeError):
        controller.check()


def test_controller_start_after_stop():

    controller = AutonomousController()

    controller.stop()

    assert controller.stopped is True

    controller.start()

    assert controller.running is True
    assert controller.stopped is False

    controller.check()
