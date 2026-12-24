import pytest
from src.model.servo_config import ServoConfig

def test_valid_config():
    ServoConfig(1, "XL430", 2048, 100).validate()

@pytest.mark.parametrize("servo_id", [0, 253, -1])
def test_invalid_id(servo_id):
    with pytest.raises(ValueError):
        ServoConfig(servo_id, "servo", 2048, 100).validate()

def test_invalid_position():
    with pytest.raises(ValueError):
        ServoConfig(1, "servo", 4096, 100).validate()

def test_empty_name():
    with pytest.raises(ValueError):
        ServoConfig(1, " ", 2048, 100).validate()
