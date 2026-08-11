import re
import uuid

from sqlalchemy.orm import Session

from app.devices.factory import get_device_provider
from app.devices.provider import DeviceCommand
from app.models import ActivitySource, Device
from app.services.device_service import DeviceNotFoundError, DeviceService


class AssistantService:
    """Small, intentionally allow-listed natural-language control surface.

    It accepts only deterministic device commands. It neither exposes infrastructure
    nor delegates permissions to an external model.
    """

    def __init__(self, session: Session) -> None:
        self._session = session
        self._devices = DeviceService(session, get_device_provider())

    def respond(self, message: str, owner_id: uuid.UUID) -> tuple[str, str, Device | None]:
        normalized = " ".join(message.lower().strip().split())
        devices = self._devices.list_devices(owner_id)
        device = self._find_device(normalized, devices)

        if device is None:
            names = ", ".join(item.name for item in devices[:5])
            return (f"I couldn't match a device. Try a command such as 'turn on Kitchen Light'. Available devices include: {names}.", "clarification", None)

        command = self._command(normalized)
        if command is None:
            return (f"I found {device.name}, but I only support turning devices on or off, setting light brightness, fan speed, or AC temperature.", "clarification", None)

        try:
            updated = self._devices.execute(device.id, command, ActivitySource.AI, owner_id)
        except DeviceNotFoundError:
            return ("That device is no longer available.", "clarification", None)
        except Exception as error:
            return (f"I couldn't complete that action: {error}", "clarification", None)

        return (f"Done — {updated.name} is now {updated.status.value}.", "action", updated)

    @staticmethod
    def _find_device(message: str, devices: list[Device]) -> Device | None:
        exact = [device for device in devices if device.name.lower() in message]
        if exact:
            return max(exact, key=lambda item: len(item.name))
        words = set(re.findall(r"[a-z0-9]+", message))
        matches = [device for device in devices if set(re.findall(r"[a-z0-9]+", device.name.lower())).issubset(words)]
        return matches[0] if len(matches) == 1 else None

    @staticmethod
    def _command(message: str) -> DeviceCommand | None:
        if re.search(r"\b(turn )?on\b", message):
            return DeviceCommand(action="turn_on")
        if re.search(r"\b(turn )?off\b", message):
            return DeviceCommand(action="turn_off")
        brightness = re.search(r"(?:brightness|bright)\D*(\d{1,3})", message)
        if brightness:
            return DeviceCommand(action="set_brightness", value=int(brightness.group(1)))
        speed = re.search(r"(?:fan )?speed\D*(\d)", message)
        if speed:
            return DeviceCommand(action="set_fan_speed", value=int(speed.group(1)))
        temperature = re.search(r"(?:temperature|temp)\D*(\d{2}(?:\.\d+)?)", message)
        if temperature:
            return DeviceCommand(action="set_ac_temperature", value=float(temperature.group(1)))
        return None
