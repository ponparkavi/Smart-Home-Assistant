from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel


class ActivityResponse(BaseModel):
    id: UUID
    device_id: UUID | None
    device_name: str | None
    source: str
    action: str
    summary: str
    details: dict[str, Any]
    created_at: datetime
