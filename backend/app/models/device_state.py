import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class DeviceState(Base):
    __tablename__ = "device_states"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    device_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("devices.id", ondelete="CASCADE"), unique=True, index=True, nullable=False
    )
    power: Mapped[bool | None] = mapped_column(Boolean)
    brightness: Mapped[int | None] = mapped_column(Integer)
    fan_speed: Mapped[int | None] = mapped_column(Integer)
    target_temperature: Mapped[float | None] = mapped_column(Float)
    mode: Mapped[str | None] = mapped_column(String(32))
    temperature: Mapped[float | None] = mapped_column(Float)
    humidity: Mapped[float | None] = mapped_column(Float)
    energy_usage: Mapped[float | None] = mapped_column(Float)
    state_data: Mapped[dict[str, object]] = mapped_column(JSON, default=dict, nullable=False)
    reported_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    device: Mapped["Device"] = relationship(back_populates="state")
