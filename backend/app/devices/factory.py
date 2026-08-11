from functools import lru_cache

from app.core.config import get_settings
from app.devices.provider import DeviceProvider
from app.devices.simulator import SimulatorDeviceProvider


@lru_cache
def get_device_provider() -> DeviceProvider:
    """Select a provider once per process without exposing it to routes or AI."""
    provider_name = get_settings().device_provider
    if provider_name == "simulator":
        return SimulatorDeviceProvider()
    raise RuntimeError(f"Device provider '{provider_name}' is not configured in this phase.")
