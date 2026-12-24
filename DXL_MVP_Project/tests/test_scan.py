from src.model.config_repository import ConfigRepository
from src.model.servo_config import ServoConfig
from src.hardware.dxl_controller import SimulatedDXLController
from src.presenter.main_presenter import MainPresenter
from src.view.console_view import ConsoleView


def create_presenter(tmp_path, controller):

    repository = ConfigRepository(
        str(tmp_path / "servos.json")
    )

    repository.save([
        ServoConfig(i, f"XL430-W250 #{i}")
        for i in range(1, 5)
    ])

    return MainPresenter(
        repository,
        controller,
        ConsoleView()
    )


def test_scan_all_four_servos(tmp_path):

    controller = SimulatedDXLController()
    presenter = create_presenter(tmp_path, controller)

    presenter.connect_controller()

    results = presenter.scan_servos()

    assert results == {
        1: True,
        2: True,
        3: True,
        4: True
    }


def test_scan_with_one_offline_servo(tmp_path):

    class PartiallyOfflineController(SimulatedDXLController):

        def ping(self, servo_id):

            if servo_id == 3:
                raise RuntimeError("Servo is offline")

            return super().ping(servo_id)

    controller = PartiallyOfflineController()
    presenter = create_presenter(tmp_path, controller)

    presenter.connect_controller()

    results = presenter.scan_servos()

    assert results == {
        1: True,
        2: True,
        3: False,
        4: True
    }

def test_scan_with_wrong_model(tmp_path):

    class WrongModelController(SimulatedDXLController):

        def ping(self, servo_id):
            return 999

    controller = WrongModelController()

    presenter = create_presenter(
        tmp_path,
        controller
    )

    presenter.connect_controller()

    results = presenter.scan_servos()

    assert results == {
        1: False,
        2: False,
        3: False,
        4: False
    }