import pytest

from src.model.config_repository import ConfigRepository
from src.model.servo_config import ServoConfig
from src.hardware.dxl_controller import SimulatedDXLController
from src.view.console_view import ConsoleView
from src.presenter.main_presenter import MainPresenter


def create_presenter(tmp_path):
    repository = ConfigRepository(
        str(tmp_path / "cfg.json")
    )

    controller = SimulatedDXLController()

    presenter = MainPresenter(
        repository,
        controller,
        ConsoleView()
    )

    return presenter, controller


def test_add_and_duplicate(tmp_path):

    presenter, controller = create_presenter(tmp_path)

    presenter.add_config(
        1,
        "XL430",
        2048,
        100
    )

    assert len(presenter.configs) == 1

    with pytest.raises(ValueError):
        presenter.add_config(
            1,
            "Duplicate",
            2048,
            100
        )


def test_simulated_move(tmp_path):

    presenter, controller = create_presenter(tmp_path)


    presenter.add_config(
        2,
        "XL430-W250 #2",
        2048,
        50
    )


    assert presenter.connect_controller() is True
    presenter.set_torque(2, True)

    presenter.move_servo(
        2,
        1500,
        50
    )


    assert controller.read_position(2) == 1500


    assert controller.torque_states[2] is True


    assert presenter.configs[0].goal_position == 1500


def test_simulated_move_all(tmp_path):

    presenter, controller = create_presenter(tmp_path)

    for servo_id in range(1, 5):
        presenter.add_config(
            servo_id,
            f"XL430-W250 #{servo_id}",
            2048,
            100
        )

    presenter.connect_controller()
    for servo_id in range(1, 5):
        presenter.set_torque(servo_id, True)

    presenter.move_all(2500)

    for servo_id in range(1, 5):
        assert controller.read_position(servo_id) == 2500
        assert controller.torque_states[servo_id] is True


def test_simulated_disconnect(tmp_path):

    presenter, controller = create_presenter(tmp_path)

    presenter.connect_controller()

    presenter.disconnect_controller()

    assert controller.connected is False