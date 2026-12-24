from src.model.servo_config import ServoConfig


class MainPresenter:

    EXPECTED_MODEL = 1060  # Dynamixel XL430-W250

    def __init__(self, repository, controller, view):
        self.repository = repository
        self.controller = controller
        self.view = view
        self.configs = self.repository.load()

    def _find_config(self, servo_id: int) -> ServoConfig:
        for config in self.configs:
            if config.servo_id == servo_id:
                return config

        raise ValueError(f"ID={servo_id} not found")

    def list_configs(self):
        self.view.show_configs(self.configs)

    def add_config(self, servo_id, name, position, velocity):
        config = ServoConfig(
            servo_id, name, position, velocity
        )
        config.validate()

        if any(c.servo_id == servo_id for c in self.configs):
            raise ValueError(
                f"Configuration with ID={servo_id} already exists"
            )

        self.configs.append(config)
        self.repository.save(self.configs)
        self.view.show_message("Configuration added.")

    def edit_config(self, servo_id, name, position, velocity):
        self._find_config(servo_id)

        updated = ServoConfig(
            servo_id, name, position, velocity
        )
        updated.validate()

        for index, config in enumerate(self.configs):
            if config.servo_id == servo_id:
                self.configs[index] = updated
                break

        self.repository.save(self.configs)
        self.view.show_message("Configuration updated.")

    def delete_config(self, servo_id):
        self._find_config(servo_id)

        self.configs = [
            c for c in self.configs
            if c.servo_id != servo_id
        ]

        self.repository.save(self.configs)
        self.view.show_message("Configuration deleted.")

    def connect_controller(self):
        connected = self.controller.connect()

        if connected:
            self.view.show_message("Controller connected.")
        else:
            self.view.show_message("Connection failed.")

        return connected

    def disconnect_controller(self):
        self.controller.disconnect()

    def set_torque(self, servo_id, enabled):
        self._find_config(servo_id)

        self.controller.set_torque(
            servo_id, enabled
        )

        self.view.show_message(
            f"Servo ID={servo_id}: "
            f"Torque {'ON' if enabled else 'OFF'}."
        )

    def move_servo(self, servo_id, position, velocity=None):
        config = self._find_config(servo_id)

        if velocity is None:
            velocity = config.profile_velocity

        if not 0 <= position <= 4095:
            raise ValueError(
                "Position must be in range 0..4095"
            )

        if not 0 <= velocity <= 32767:
            raise ValueError(
                "Velocity must be in range 0..32767"
            )

        # Torque must be enabled explicitly.
        self.controller.set_position(
            servo_id,
            position,
            velocity
        )

        config.goal_position = position
        config.profile_velocity = velocity

        self.repository.save(self.configs)

        self.view.show_message(
            f"Command sent to servo ID={servo_id}."
        )

    def move_all(self, position):
        if not 0 <= position <= 4095:
            raise ValueError(
                "Position must be in range 0..4095"
            )

        for config in self.configs:
            self.move_servo(
                config.servo_id,
                position,
                config.profile_velocity
            )

    def read_position(self, servo_id):
        self._find_config(servo_id)

        position = self.controller.read_position(
            servo_id
        )

        self.view.show_message(
            f"Servo ID={servo_id}: position={position}"
        )

        return position

    def scan_servos(self) -> dict:
        results = {}

        for config in self.configs:
            try:
                model_number = self.controller.ping(
                    config.servo_id
                )

                if model_number != self.EXPECTED_MODEL:
                    raise RuntimeError(
                        f"Wrong model number: {model_number}. "
                        f"Expected XL430-W250 "
                        f"({self.EXPECTED_MODEL})"
                    )

                results[config.servo_id] = True

            except RuntimeError as error:
                print(
                    f"Servo ID={config.servo_id}: {error}"
                )
                results[config.servo_id] = False

        return results

    def update_velocity(self, servo_id, velocity):
        config = self._find_config(servo_id)

        if not 0 <= velocity <= 32767:
            raise ValueError(
                "Velocity must be in range 0..32767"
            )

        config.profile_velocity = velocity

        self.repository.save(self.configs)

        self.view.show_message(
            f"Servo ID={servo_id}: velocity={velocity}"
        )