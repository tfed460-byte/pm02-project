"""
Dynamixel XL430-W250 controller.

Protocol: 2.0
Default mode: simulation
Hardware communication: Dynamixel SDK
"""

from typing import Optional


class DXLController:
    """Controller for physical Dynamixel XL430-W250 servos."""

    ADDR_TORQUE_ENABLE = 64
    ADDR_PROFILE_VELOCITY = 112
    ADDR_GOAL_POSITION = 116
    ADDR_PRESENT_POSITION = 132

    PROTOCOL_VERSION = 2.0
    MODEL_NUMBER = 1060

    MIN_ID = 1
    MAX_ID = 252
    MIN_POSITION = 0
    MAX_POSITION = 4095
    MAX_PROFILE_VELOCITY = 32767

    def __init__(
        self,
        port_name: str = "COM4",
        baudrate: int = 9600
    ):
        self.port_name = port_name
        self.baudrate = baudrate

        self.port_handler = None
        self.packet_handler = None

        self.connected = False
        self.torque_states = {}

    def connect(self) -> bool:
        if self.connected:
            return True

        try:
            from dynamixel_sdk import PortHandler, PacketHandler
        except ImportError as exc:
            raise RuntimeError(
                "Dynamixel SDK is not installed. "
                "Run: pip install dynamixel-sdk"
            ) from exc

        port = PortHandler(self.port_name)
        packet = PacketHandler(self.PROTOCOL_VERSION)

        if not port.openPort():
            raise RuntimeError(
                f"Cannot open serial port {self.port_name}"
            )

        if not port.setBaudRate(self.baudrate):
            port.closePort()
            raise RuntimeError(
                f"Cannot set baudrate {self.baudrate}"
            )

        self.port_handler = port
        self.packet_handler = packet
        self.connected = True

        print(
            f"[DXL] Connected: {self.port_name}, "
            f"{self.baudrate} baud"
        )

        return True

    def disconnect(self) -> None:
        if self.port_handler is not None:
            self.port_handler.closePort()

        self.connected = False
        self.torque_states.clear()

        self.port_handler = None
        self.packet_handler = None

        print("[DXL] Disconnected")

    def _ensure_connected(self) -> None:
        if (
            not self.connected
            or self.port_handler is None
            or self.packet_handler is None
        ):
            raise RuntimeError("DXL controller is not connected")

    def _validate_id(self, servo_id: int) -> None:
        if not self.MIN_ID <= servo_id <= self.MAX_ID:
            raise ValueError("Servo ID must be in range 1..252")

    def _check(self, result: int, error: int) -> None:
        if result != 0:
            message = self.packet_handler.getTxRxResult(result)
            raise RuntimeError(f"Communication error: {message}")

        if error != 0:
            message = self.packet_handler.getRxPacketError(error)
            raise RuntimeError(f"Servo hardware error: {message}")

    def ping(self, servo_id: int) -> int:
        self._ensure_connected()
        self._validate_id(servo_id)

        model_number, result, error = self.packet_handler.ping(
            self.port_handler,
            servo_id
        )

        self._check(result, error)
        return model_number

    def set_torque(self, servo_id: int, enabled: bool) -> None:
        self._ensure_connected()
        self._validate_id(servo_id)

        result, error = self.packet_handler.write1ByteTxRx(
            self.port_handler,
            servo_id,
            self.ADDR_TORQUE_ENABLE,
            1 if enabled else 0
        )

        self._check(result, error)

        self.torque_states[servo_id] = enabled

    def set_position(
        self,
        servo_id: int,
        position: int,
        velocity: int = 100
    ) -> None:
        self._ensure_connected()
        self._validate_id(servo_id)

        if not self.MIN_POSITION <= position <= self.MAX_POSITION:
            raise ValueError("Position must be in range 0..4095")

        if not 0 <= velocity <= self.MAX_PROFILE_VELOCITY:
            raise ValueError("Velocity must be in range 0..32767")

        if not self.torque_states.get(servo_id, False):
            raise RuntimeError(
                f"Torque is disabled for servo ID={servo_id}"
            )

        # Set Profile Velocity (address 112).
        result, error = self.packet_handler.write4ByteTxRx(
            self.port_handler,
            servo_id,
            self.ADDR_PROFILE_VELOCITY,
            velocity
        )
        self._check(result, error)

        # Set Goal Position (address 116).
        result, error = self.packet_handler.write4ByteTxRx(
            self.port_handler,
            servo_id,
            self.ADDR_GOAL_POSITION,
            position
        )
        self._check(result, error)

    def read_position(self, servo_id: int) -> int:
        self._ensure_connected()
        self._validate_id(servo_id)

        value, result, error = self.packet_handler.read4ByteTxRx(
            self.port_handler,
            servo_id,
            self.ADDR_PRESENT_POSITION
        )

        self._check(result, error)
        return value


class SimulatedDXLController:
    """Safe simulator. Does not access COM ports or physical hardware."""

    MIN_ID = 1
    MAX_ID = 252
    MAX_POSITION = 4095
    MAX_PROFILE_VELOCITY = 32767
    MODEL_NUMBER = 1060

    def __init__(self):
        self.connected = False

        self.positions = {
            servo_id: 2048
            for servo_id in range(1, 5)
        }

        self.velocities = {
            servo_id: 100
            for servo_id in range(1, 5)
        }

        self.torque_states = {
            servo_id: False
            for servo_id in range(1, 5)
        }

    def connect(self) -> bool:
        self.connected = True
        print("[SIM] Simulation controller connected")
        return True

    def disconnect(self) -> None:
        self.connected = False
        print("[SIM] Simulation controller disconnected")

    def _require_connection(self) -> None:
        if not self.connected:
            raise RuntimeError("Simulation controller is not connected")

    def _validate_id(self, servo_id: int) -> None:
        if not self.MIN_ID <= servo_id <= self.MAX_ID:
            raise ValueError("Servo ID must be in range 1..252")

    def _register_servo(self, servo_id: int) -> None:
        self._validate_id(servo_id)

        self.positions.setdefault(servo_id, 2048)
        self.velocities.setdefault(servo_id, 100)
        self.torque_states.setdefault(servo_id, False)

    def ping(self, servo_id: int) -> int:
        self._require_connection()
        self._register_servo(servo_id)

        print(f"[SIM] Servo ID={servo_id}: online")
        return 1060

    def set_torque(self, servo_id: int, enabled: bool) -> None:
        self._require_connection()
        self._register_servo(servo_id)

        self.torque_states[servo_id] = enabled

        print(
            f"[SIM] ID={servo_id}: "
            f"Torque {'ON' if enabled else 'OFF'}"
        )

    def set_position(
        self,
        servo_id: int,
        position: int,
        velocity: int = 100
    ) -> None:
        self._require_connection()
        self._register_servo(servo_id)

        if not 0 <= position <= self.MAX_POSITION:
            raise ValueError("Position must be in range 0..4095")

        if not 0 <= velocity <= self.MAX_PROFILE_VELOCITY:
            raise ValueError("Velocity must be in range 0..32767")

        if not self.torque_states.get(servo_id, False):
                raise RuntimeError(
                f"Torque is disabled for servo ID={servo_id}"
                )
        self.velocities[servo_id] = velocity
        self.positions[servo_id] = position

        print(
            f"[SIM] ID={servo_id}: "
            f"position={position}, velocity={velocity}"
        )

    def read_position(self, servo_id: int) -> int:
        self._require_connection()
        self._register_servo(servo_id)

        return self.positions[servo_id]