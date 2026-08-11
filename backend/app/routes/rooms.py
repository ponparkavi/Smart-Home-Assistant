from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.security import get_current_user
from app.db.session import get_db_session
from app.models import Room, User
from app.schemas.rooms import RoomCreateRequest, RoomResponse, RoomUpdateRequest

router = APIRouter(prefix="/rooms", tags=["rooms"])


def _room_response(room: Room) -> RoomResponse:
    return RoomResponse(id=room.id, name=room.name, icon=room.icon, device_count=len(room.devices))


def _get_room(session: Session, room_id: UUID, user_id: UUID) -> Room:
    room = session.scalar(select(Room).options(selectinload(Room.devices)).where(Room.id == room_id, Room.owner_id == user_id))
    if room is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found.")
    return room


@router.get("", response_model=list[RoomResponse])
def list_rooms(session: Session = Depends(get_db_session), user: User = Depends(get_current_user)) -> list[RoomResponse]:
    rooms = session.scalars(select(Room).options(selectinload(Room.devices)).where(Room.owner_id == user.id).order_by(Room.name)).all()
    return [_room_response(room) for room in rooms]


@router.post("", response_model=RoomResponse, status_code=status.HTTP_201_CREATED)
def create_room(payload: RoomCreateRequest, session: Session = Depends(get_db_session), user: User = Depends(get_current_user)) -> RoomResponse:
    room = Room(owner_id=user.id, name=payload.name.strip(), icon=payload.icon)
    session.add(room)
    session.commit()
    session.refresh(room)
    return _room_response(room)


@router.patch("/{room_id}", response_model=RoomResponse)
def update_room(room_id: UUID, payload: RoomUpdateRequest, session: Session = Depends(get_db_session), user: User = Depends(get_current_user)) -> RoomResponse:
    room = _get_room(session, room_id, user.id)
    room.name = payload.name.strip()
    room.icon = payload.icon
    session.commit()
    return _room_response(room)


@router.delete("/{room_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_room(room_id: UUID, session: Session = Depends(get_db_session), user: User = Depends(get_current_user)) -> Response:
    room = _get_room(session, room_id, user.id)
    if room.devices:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Move or remove this room's devices before deleting it.")
    session.delete(room)
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
