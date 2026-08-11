from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.security import get_current_user
from app.db.session import get_db_session
from app.devices.errors import DeviceProviderError
from app.devices.factory import get_device_provider
from app.devices.provider import DeviceCommand
from app.models import ActivitySource, Device, User
from app.models.automation import Automation
from app.models.room import Room
from app.schemas.automations import AutomationCreateRequest, AutomationResponse, AutomationUpdateRequest
from app.schemas.devices import DeviceResponse, DeviceStateResponse
from app.services.device_service import DeviceNotFoundError, DeviceService
from app.websocket.manager import manager

router = APIRouter(prefix="/automations", tags=["automations"])


def _query():
    return select(Automation).options(joinedload(Automation.device))


def _response(item: Automation) -> AutomationResponse:
    return AutomationResponse(id=item.id, name=item.name, enabled=item.enabled, device_id=item.device_id, device_name=item.device.name, action=item.command["action"], value=item.command.get("value"))


def _device_response(device: Device) -> DeviceResponse:
    return DeviceResponse(
        id=device.id, room_id=device.room_id, room_name=device.room.name, name=device.name,
        type=device.device_type.value, status=device.status.value, online=device.online,
        capabilities=device.capabilities,
        state=DeviceStateResponse.model_validate(device.state, from_attributes=True) if device.state else None,
    )


def _get(session: Session, automation_id: UUID, user_id: UUID) -> Automation:
    item = session.scalar(_query().where(Automation.id == automation_id, Automation.owner_id == user_id))
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Automation not found.")
    return item


@router.get("", response_model=list[AutomationResponse])
def list_automations(session: Session = Depends(get_db_session), user: User = Depends(get_current_user)) -> list[AutomationResponse]:
    return [_response(item) for item in session.scalars(_query().where(Automation.owner_id == user.id).order_by(Automation.name)).all()]


@router.post("", response_model=AutomationResponse, status_code=status.HTTP_201_CREATED)
def create_automation(payload: AutomationCreateRequest, session: Session = Depends(get_db_session), user: User = Depends(get_current_user)) -> AutomationResponse:
    device = session.scalar(select(Device).join(Device.room).where(Device.id == payload.device_id, Room.owner_id == user.id))
    if device is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found.")
    item = Automation(owner_id=user.id, device_id=device.id, name=payload.name.strip(), enabled=payload.enabled, command={"action": payload.action, "value": payload.value})
    session.add(item)
    session.commit()
    return _response(session.scalar(_query().where(Automation.id == item.id)))


@router.patch("/{automation_id}", response_model=AutomationResponse)
def update_automation(automation_id: UUID, payload: AutomationUpdateRequest, session: Session = Depends(get_db_session), user: User = Depends(get_current_user)) -> AutomationResponse:
    item = _get(session, automation_id, user.id)
    if payload.name is not None: item.name = payload.name.strip()
    if payload.enabled is not None: item.enabled = payload.enabled
    session.commit()
    return _response(item)


@router.delete("/{automation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_automation(automation_id: UUID, session: Session = Depends(get_db_session), user: User = Depends(get_current_user)) -> None:
    session.delete(_get(session, automation_id, user.id))
    session.commit()


@router.post("/{automation_id}/run", response_model=AutomationResponse)
async def run_automation(automation_id: UUID, session: Session = Depends(get_db_session), user: User = Depends(get_current_user)) -> AutomationResponse:
    item = _get(session, automation_id, user.id)
    if not item.enabled:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Enable this automation before running it.")
    try:
        device = DeviceService(session, get_device_provider()).execute(item.device_id, DeviceCommand(**item.command), ActivitySource.AUTOMATION, user.id)
    except DeviceNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found.") from error
    except DeviceProviderError as error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(error)) from error
    await manager.broadcast_to_user(str(user.id), {"event": "device_state_changed", "device": _device_response(device).model_dump(mode="json")})
    return _response(item)
