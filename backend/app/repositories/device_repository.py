import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import Device
from app.models import Room


class DeviceRepository:
    """Database access for device aggregates; provider calls never happen here."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def get(self, device_id: uuid.UUID, owner_id: uuid.UUID | None = None) -> Device | None:
        query = self._device_query().where(Device.id == device_id)
        if owner_id is not None:
            query = query.join(Device.room).where(Room.owner_id == owner_id)
        return self._session.scalar(query)

    def list_all(self, owner_id: uuid.UUID | None = None) -> list[Device]:
        query = self._device_query()
        if owner_id is not None:
            query = query.join(Device.room).where(Room.owner_id == owner_id)
        return list(self._session.scalars(query.order_by(Device.name)))

    def save(self, device: Device) -> None:
        self._session.add(device)
        self._session.flush()

    @staticmethod
    def _device_query():
        return select(Device).options(selectinload(Device.state), selectinload(Device.room))
