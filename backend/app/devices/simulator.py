from copy import deepcopy
from typing import Any

from app.devices.errors import DeviceOfflineError, InvalidDeviceCommandError, UnsupportedDeviceCommandError
from app.devices.provider import DeviceCommand, DeviceProvider, DeviceSnapshot, ProviderDevice
from app.models.device import DeviceStatus, DeviceType


class SimulatorDeviceProvider(DeviceProvider):
    """In-process provider for deterministic virtual devices.

    It keeps a short-lived provider cache. The database remains the durable state
    source because first access initializes the cache from the service descriptor.
    """

    def __init__(self) -> None:
        self._states: dict[str, DeviceSnapshot] = {}

    def read_state(self, device: ProviderDevice) -> DeviceSnapshot:
        snapshot = self._states.setdefault(device.external_id, self._initial_state(device))
        return self._copy_snapshot(snapshot)

    def execute(self, device: ProviderDevice, command: DeviceCommand) -> DeviceSnapshot:
        if not device.online:
            raise DeviceOfflineError("The device is offline.")

        current = self.read_state(device)
        values = deepcopy(current.values)
        self._validate_command(device, command)

        if command.action == "turn_on":
            values["power"] = True
            status = DeviceStatus.ON
        elif command.action == "turn_off":
            values["power"] = False
            status = DeviceStatus.OFF
        elif command.action == "set_brightness":
            values["brightness"] = int(command.value)  # validated above
            status = DeviceStatus.ON if values.get("power") else DeviceStatus.OFF
        elif command.action == "set_fan_speed":
            values["fan_speed"] = int(command.value)  # validated above
            status = DeviceStatus.ON if values.get("power") else DeviceStatus.OFF
        elif command.action == "set_ac_temperature":
            values["target_temperature"] = float(command.value)  # validated above
            status = DeviceStatus.ON if values.get("power") else DeviceStatus.OFF
        else:  # Defensive guard for future action additions.
            raise UnsupportedDeviceCommandError(f"Unsupported command: {command.action}")

        result = DeviceSnapshot(status=status, online=True, values=values)
        self._states[device.external_id] = result
        return self._copy_snapshot(result)

    def _initial_state(self, device: ProviderDevice) -> DeviceSnapshot:
        values = self._default_values(device.device_type)
        values.update({key: value for key, value in device.known_state.items() if value is not None})
        status = DeviceStatus.UNKNOWN if device.device_type is DeviceType.TEMPERATURE_SENSOR else (
            DeviceStatus.ON if values.get("power") else DeviceStatus.OFF
        )
        return DeviceSnapshot(status=status, online=device.online, values=values)

    @staticmethod
    def _default_values(device_type: DeviceType) -> dict[str, Any]:
        if device_type is DeviceType.LIGHT:
            return {"power": False, "brightness": 50}
        if device_type is DeviceType.FAN:
            return {"power": False, "fan_speed": 1}
        if device_type is DeviceType.AC:
            return {"power": False, "target_temperature": 24.0, "mode": "cool"}
        if device_type is DeviceType.TEMPERATURE_SENSOR:
            return {"temperature": 24.0, "humidity": 50.0}
        if device_type is DeviceType.SMART_PLUG:
            return {"power": False, "energy_usage": 0.0}
        raise UnsupportedDeviceCommandError(f"Unsupported device type: {device_type}")

    @staticmethod
    def _validate_command(device: ProviderDevice, command: DeviceCommand) -> None:
        allowed = {
            DeviceType.LIGHT: {"turn_on", "turn_off", "set_brightness"},
            DeviceType.FAN: {"turn_on", "turn_off", "set_fan_speed"},
            DeviceType.AC: {"turn_on", "turn_off", "set_ac_temperature"},
            DeviceType.SMART_PLUG: {"turn_on", "turn_off"},
            DeviceType.TEMPERATURE_SENSOR: set(),
        }
        if command.action not in allowed[device.device_type]:
            raise UnsupportedDeviceCommandError(f"{command.action} is not supported by this {device.device_type.value}.")
        if command.action == "set_brightness" and (type(command.value) is not int or not 0 <= command.value <= 100):
            raise InvalidDeviceCommandError("Brightness must be an integer from 0 to 100.")
        if command.action == "set_fan_speed" and (type(command.value) is not int or command.value not in {1, 2, 3}):
            raise InvalidDeviceCommandError("Fan speed must be 1, 2, or 3.")
        if command.action == "set_ac_temperature" and (
            type(command.value) not in {int, float} or not 16 <= float(command.value) <= 30
        ):
            raise InvalidDeviceCommandError("AC temperature must be between 16 and 30°C.")

    @staticmethod
    def _copy_snapshot(snapshot: DeviceSnapshot) -> DeviceSnapshot:
        return DeviceSnapshot(status=snapshot.status, online=snapshot.online, values=deepcopy(snapshot.values))
