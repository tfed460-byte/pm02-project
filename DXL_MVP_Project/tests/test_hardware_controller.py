import sys
from types import SimpleNamespace

import pytest

from src.hardware.dxl_controller import DXLController


class FakePortHandler:

    instances = []

    def __init__(self, port_name):
        self.port_name = port_name
        self.baudrate = None
        self.opened = False
        self.closed = False
        FakePortHandler.instances.append(self)

    def openPort(self):
        self.opened = True
        return True

    def setBaudRate(self, baudrate):
        self.baudrate = baudrate
        return True

    def closePort(self):
        self.closed = True


class FakePacketHandler:

    instances = []

    def __init__(self, protocol_version):
        self.protocol_version = protocol_version
        self.calls = []
        self.position = 2500
        self.write4_result = (0, 0)

        FakePacketHandler.instances.append(self)

    def ping(self, port, servo_id):
        self.calls.append(("ping", servo_id))
        return 1060, 0, 0

    def write1ByteTxRx(
        self, port, servo_id, address, value
    ):
        self.calls.append(
            ("write1", servo_id, address, value)
        )
        return 0, 0

    def write4ByteTxRx(
        self, port, servo_id, address, value
    ):
        self.calls.append(
            ("write4", servo_id, address, value)
        )
        return self.write4_result

    def read4ByteTxRx(
        self, port, servo_id, address
    ):
        self.calls.append(
            ("read4", servo_id, address)
        )
        return self.position, 0, 0

    def getTxRxResult(self, result):
        return "Mock communication error"

    def getRxPacketError(self, error):
        return "Mock servo error"


@pytest.fixture
def fake_sdk(monkeypatch):

    FakePortHandler.instances.clear()
    FakePacketHandler.instances.clear()

    fake_module = SimpleNamespace(
        PortHandler=FakePortHandler,
        PacketHandler=FakePacketHandler
    )

    monkeypatch.setitem(
        sys.modules,
        "dynamixel_sdk",
        fake_module
    )


def test_hardware_connection(fake_sdk):

    controller = DXLController(
        port_name="COM4",
        baudrate=9600
    )

    assert controller.connect() is True

    port = controller.port_handler
    packet = controller.packet_handler

    assert port.port_name == "COM4"
    assert port.baudrate == 9600
    assert packet.protocol_version == 2.0

    controller.disconnect()

    assert port.closed is True


def test_hardware_commands(fake_sdk):

    controller = DXLController("COM4", 9600)
    controller.connect()

    assert controller.ping(1) == 1060

    controller.set_torque(1, True)

    controller.set_position(
        1,
        2500,
        100
    )

    position = controller.read_position(1)

    assert position == 2500

    calls = controller.packet_handler.calls

    assert ("write1", 1, 64, 1) in calls
    assert ("write4", 1, 112, 100) in calls
    assert ("write4", 1, 116, 2500) in calls
    assert ("read4", 1, 132) in calls

    controller.disconnect()


def test_position_requires_torque(fake_sdk):

    controller = DXLController("COM4", 9600)
    controller.connect()

    with pytest.raises(
        RuntimeError,
        match="Torque is disabled"
    ):
        controller.set_position(1, 2500, 100)

    controller.disconnect()


def test_communication_error(fake_sdk):

    controller = DXLController("COM4", 9600)
    controller.connect()

    controller.set_torque(1, True)

    controller.packet_handler.write4_result = (1, 0)

    with pytest.raises(
        RuntimeError,
        match="Mock communication error"
    ):
        controller.set_position(1, 2500, 100)

    controller.disconnect()