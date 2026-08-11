from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.db.session import get_db_session
from app.models import User
from app.schemas.assistant import AssistantMessageRequest, AssistantMessageResponse
from app.services.assistant_service import AssistantService

router = APIRouter(prefix="/assistant", tags=["assistant"])


@router.post("/messages", response_model=AssistantMessageResponse)
def send_message(payload: AssistantMessageRequest, session: Session = Depends(get_db_session), user: User = Depends(get_current_user)) -> AssistantMessageResponse:
    message, kind, device = AssistantService(session).respond(payload.message, user.id)
    return AssistantMessageResponse(message=message, kind=kind, device_id=device.id if device else None)
