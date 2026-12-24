from dataclasses import dataclass, asdict


@dataclass
class ServoConfig:
    servo_id: int
    name: str
    goal_position: int = 2048
    profile_velocity: int = 100

    MAX_ID = 252
    MAX_POSITION = 4095
    MAX_PROFILE_VELOCITY = 32767

    def validate(self) -> None:
        if not 1 <= self.servo_id <= self.MAX_ID:
            raise ValueError("Servo ID must be in range 1..252")

        if not self.name.strip():
            raise ValueError("Name cannot be empty")

        if not 0 <= self.goal_position <= self.MAX_POSITION:
            raise ValueError("Goal position must be in range 0..4095")

        if not 0 <= self.profile_velocity <= self.MAX_PROFILE_VELOCITY:
            raise ValueError("Profile velocity must be in range 0..32767")

    def to_dict(self):
        return asdict(self)