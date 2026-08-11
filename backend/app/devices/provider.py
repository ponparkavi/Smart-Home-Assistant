from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Literal

from app.models.device import DeviceStatus, DeviceType

DeviceAction = Literal["turn_on", "turn_off", "set_brightness", "set_fan_speed", "set_ac_temperature"]


@dataclass(frozen=True, slots=True)
class ProviderDevice:
    """Provider-safe descriptor. Providers receive no ORM session or database access."""

    external_id: str
    device_type: DeviceType
    online: bool
    capabilities: dict[str, object]
    known_state: dict[str, Any]


@dataclass(frozen=True, slots=True)
class DeviceCommand:
    action: DeviceAction
    value: int | float | None = None


@dataclass(frozen=True, slots=True)
class DeviceSnapshot:
    status: DeviceStatus
    online: bool
    values: dict[str, Any] = field(default_factory=dict)


class DeviceProvider(ABC):
    """Hardware-provider boundary used exclusively by the device service."""

    @abstractmethod
    def read_state(self, device: ProviderDevice) -> DeviceSnapshot:
        """Retrieve the latest provider state for a known device."""

    @abstractmethod
    def execute(self, device: ProviderDevice, command: DeviceCommand) -> DeviceSnapshot:
        """Execute one validated command and return the resulting provider state."""
