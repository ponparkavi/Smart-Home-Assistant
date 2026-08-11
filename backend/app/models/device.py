import enum
import uuid

from sqlalchemy import Boolean, Enum, ForeignKey, JSON, String, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import TimestampMixin


class DeviceType(str, enum.Enum):
    LIGHT = "light"
    FAN = "fan"
    AC = "ac"
    TEMPERATURE_SENSOR = "temperature_sensor"
    SMART_PLUG = "smart_plug"


class DeviceStatus(str, enum.Enum):
    ON = "on"
    OFF = "off"
    UNKNOWN = "unknown"


def _enum_values(enum_class: type[enum.Enum]) -> list[str]:
    """Persist the enum values created by the Alembic PostgreSQL migration."""
    return [member.value for member in enum_class]


class Device(TimestampMixin, Base):
    __tablename__ = "devices"
    __table_args__ = (UniqueConstraint("room_id", "provider_device_id", name="uq_devices_room_provider_device"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    room_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("rooms.id", ondelete="CASCADE"), index=True, nullable=False)
    provider_device_id: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    device_type: Mapped[DeviceType] = mapped_column(
        Enum(DeviceType, name="device_type", values_callable=_enum_values), index=True, nullable=False
    )
    status: Mapped[DeviceStatus] = mapped_column(
        Enum(DeviceStatus, name="device_status", values_callable=_enum_values), default=DeviceStatus.OFF, nullable=False
    )
    online: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    capabilities: Mapped[dict[str, object]] = mapped_column(JSON, default=dict, nullable=False)

    room: Mapped["Room"] = relationship(back_populates="devices")
    state: Mapped["DeviceState"] = relationship(back_populates="device", cascade="all, delete-orphan", uselist=False)
    activity_logs: Mapped[list["ActivityLog"]] = relationship(back_populates="device")
