import enum
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, JSON, String, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class ActivitySource(str, enum.Enum):
    USER = "user"
    AI = "ai"
    AUTOMATION = "automation"
    SYSTEM = "system"


def _enum_values(enum_class: type[enum.Enum]) -> list[str]:
    """Persist the enum values created by the Alembic PostgreSQL migration."""
    return [member.value for member in enum_class]


class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), index=True)
    device_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("devices.id", ondelete="SET NULL"), index=True)
    source: Mapped[ActivitySource] = mapped_column(
        Enum(ActivitySource, name="activity_source", values_callable=_enum_values), index=True, nullable=False
    )
    action: Mapped[str] = mapped_column(String(80), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    details: Mapped[dict[str, object]] = mapped_column(JSON, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    user: Mapped["User | None"] = relationship(back_populates="activity_logs")
    device: Mapped["Device | None"] = relationship(back_populates="activity_logs")
