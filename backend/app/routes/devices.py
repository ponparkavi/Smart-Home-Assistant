from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.db.session import get_db_session
from app.devices.errors import DeviceOfflineError, DeviceProviderError
from app.devices.factory import get_device_provider
from app.devices.provider import DeviceCommand
from app.models import ActivitySource, Device, User
from app.schemas.devices import DeviceControlRequest, DeviceResponse, DeviceStateResponse
from app.services.device_service import DeviceNotFoundError, DeviceService
from app.websocket.manager import manager

router = APIRouter(prefix="/devices", tags=["devices"])


def _service(session: Session) -> DeviceService:
    return DeviceService(session, get_device_provider())


def _response(device: Device) -> DeviceResponse:
    state = device.state
    return DeviceResponse(
        id=device.id,
        room_id=device.room_id,
        room_name=device.room.name,
        name=device.name,
        type=device.device_type.value,
        status=device.status.value,
        online=device.online,
        capabilities=device.capabilities,
        state=DeviceStateResponse.model_validate(state, from_attributes=True) if state else None,
    )


@router.get("", response_model=list[DeviceResponse])
def list_devices(session: Session = Depends(get_db_session), user: User = Depends(get_current_user)) -> list[DeviceResponse]:
    return [_response(device) for device in _service(session).list_devices(user.id)]


@router.get("/{device_id}", response_model=DeviceResponse)
def get_device(device_id: UUID, session: Session = Depends(get_db_session), user: User = Depends(get_current_user)) -> DeviceResponse:
    try:
        return _response(_service(session).synchronize(device_id, user.id))
    except DeviceNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found.") from error


@router.post("/{device_id}/control", response_model=DeviceResponse)
async def control_device(
    device_id: UUID,
    payload: DeviceControlRequest,
    session: Session = Depends(get_db_session),
    user: User = Depends(get_current_user),
) -> DeviceResponse:
    try:
        device = _service(session).execute(device_id, DeviceCommand(action=payload.action, value=payload.value), ActivitySource.USER, user.id)
        response = _response(device)
        await manager.broadcast_to_user(str(user.id), {"event": "device_state_changed", "device": response.model_dump(mode="json")})
        return response
    except DeviceNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found.") from error
    except DeviceOfflineError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Device is offline.") from error
    except DeviceProviderError as error:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(error)) from error
