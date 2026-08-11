from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

from app.devices.provider import DeviceAction


class AutomationCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    device_id: UUID
    action: DeviceAction
    value: int | float | None = None
    enabled: bool = True


class AutomationUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    enabled: bool | None = None


class AutomationResponse(BaseModel):
    id: UUID
    name: str
    enabled: bool
    device_id: UUID
    device_name: str
    action: Literal["turn_on", "turn_off", "set_brightness", "set_fan_speed", "set_ac_temperature"]
    value: int | float | None
