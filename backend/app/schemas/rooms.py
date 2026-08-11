from uuid import UUID

from pydantic import BaseModel, Field


class RoomCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    icon: str | None = Field(default=None, max_length=64)


class RoomUpdateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    icon: str | None = Field(default=None, max_length=64)


class RoomResponse(BaseModel):
    id: UUID
    name: str
    icon: str | None
    device_count: int
