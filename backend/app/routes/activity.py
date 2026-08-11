from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.security import get_current_user
from app.db.session import get_db_session
from app.models import ActivityLog, Device, User
from app.models.room import Room
from app.schemas.activity import ActivityResponse

router = APIRouter(prefix="/activity", tags=["activity"])


@router.get("", response_model=list[ActivityResponse])
def list_activity(
    limit: int = Query(default=50, ge=1, le=200),
    session: Session = Depends(get_db_session),
    user: User = Depends(get_current_user),
) -> list[ActivityResponse]:
    entries = session.scalars(
        select(ActivityLog)
        .outerjoin(ActivityLog.device)
        .outerjoin(Device.room)
        .options(joinedload(ActivityLog.device))
        .where(Room.owner_id == user.id)
        .order_by(ActivityLog.created_at.desc())
        .limit(limit)
    ).all()
    return [
        ActivityResponse(
            id=entry.id, device_id=entry.device_id, device_name=entry.device.name if entry.device else None,
            source=entry.source.value, action=entry.action, summary=entry.summary, details=entry.details, created_at=entry.created_at,
        )
        for entry in entries
    ]
