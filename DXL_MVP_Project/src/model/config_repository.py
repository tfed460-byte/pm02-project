import json
from pathlib import Path
from .servo_config import ServoConfig

class ConfigRepository:
    def __init__(self, path: str = "configs/servos.json"):
        self.path = Path(path)

    def load(self) -> list[ServoConfig]:
        if not self.path.exists():
            return []
        raw = json.loads(self.path.read_text(encoding="utf-8"))
        configs = [ServoConfig(**item) for item in raw]
        for config in configs:
            config.validate()
        return configs

    def save(self, configs: list[ServoConfig]) -> None:
        for config in configs:
            config.validate()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps([c.to_dict() for c in configs], indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
