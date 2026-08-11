from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field


class DeviceStateResponse(BaseModel):
    power: bool | None
    brightness: int | None
    fan_speed: int | None
    target_temperature: float | None
    mode: str | None
    temperature: float | None
    humidity: float | None
    energy_usage: float | None
    state_data: dict[str, Any]


class DeviceResponse(BaseModel):
    id: UUID
    room_id: UUID
    room_name: str
    name: str
    type: str
    status: str
    online: bool
    capabilities: dict[str, Any]
    state: DeviceStateResponse | None


class DeviceControlRequest(BaseModel):
    action: Literal["turn_on", "turn_off", "set_brightness", "set_fan_speed", "set_ac_temperature"]
    value: int | float | None = Field(default=None)
