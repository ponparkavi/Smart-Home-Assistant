from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


class AssistantMessageRequest(BaseModel):
    message: str = Field(min_length=1, max_length=500)


class AssistantMessageResponse(BaseModel):
    message: str
    kind: Literal["action", "info", "clarification"]
    device_id: UUID | None = None
