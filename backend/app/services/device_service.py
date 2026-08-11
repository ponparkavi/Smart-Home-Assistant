import uuid
from typing import Any

from sqlalchemy.orm import Session

from app.devices.provider import DeviceCommand, DeviceProvider, DeviceSnapshot, ProviderDevice
from app.models import ActivityLog, ActivitySource, Device, DeviceState
from app.repositories.device_repository import DeviceRepository


class DeviceNotFoundError(Exception):
    """Raised when the requested device does not exist."""


class DeviceService:
    """Application boundary between persistence/business logic and hardware providers."""

    def __init__(self, session: Session, provider: DeviceProvider) -> None:
        self._session = session
        self._provider = provider
        self._repository = DeviceRepository(session)

    def list_devices(self, owner_id: uuid.UUID | None = None) -> list[Device]:
        return self._repository.list_all(owner_id)

    def synchronize(self, device_id: uuid.UUID, owner_id: uuid.UUID | None = None) -> Device:
        device = self._get_device(device_id, owner_id)
        snapshot = self._provider.read_state(self._to_provider_device(device))
        self._apply_snapshot(device, snapshot)
        self._repository.save(device)
        self._session.commit()
        return device

    def synchronize_all(self) -> list[Device]:
        devices = self._repository.list_all()
        for device in devices:
            self._apply_snapshot(device, self._provider.read_state(self._to_provider_device(device)))
            self._repository.save(device)
        self._session.commit()
        return devices

    def execute(
        self, device_id: uuid.UUID, command: DeviceCommand, source: ActivitySource = ActivitySource.SYSTEM, owner_id: uuid.UUID | None = None
    ) -> Device:
        """Persist a provider-confirmed command result and audit it.

        Public control routes are deliberately deferred to Phase 5; this method is
        the single execution path those routes and AI tools will share.
        """
        device = self._get_device(device_id, owner_id)
        snapshot = self._provider.execute(self._to_provider_device(device), command)
        self._apply_snapshot(device, snapshot)
        self._session.add(
            ActivityLog(
                user_id=owner_id,
                device_id=device.id,
                source=source,
                action=command.action,
                summary=f"{device.name} → {device.status.value.upper()}",
                details={"value": command.value, "provider": "simulator"},
            )
        )
        self._repository.save(device)
        self._session.commit()
        return device

    def _get_device(self, device_id: uuid.UUID, owner_id: uuid.UUID | None = None) -> Device:
        device = self._repository.get(device_id, owner_id)
        if device is None:
            raise DeviceNotFoundError("Device was not found.")
        return device

    @staticmethod
    def _to_provider_device(device: Device) -> ProviderDevice:
        state = device.state
        return ProviderDevice(
            external_id=device.provider_device_id,
            device_type=device.device_type,
            online=device.online,
            capabilities=device.capabilities,
            known_state={
                "power": state.power if state else None,
                "brightness": state.brightness if state else None,
                "fan_speed": state.fan_speed if state else None,
                "target_temperature": state.target_temperature if state else None,
                "mode": state.mode if state else None,
                "temperature": state.temperature if state else None,
                "humidity": state.humidity if state else None,
                "energy_usage": state.energy_usage if state else None,
                **(state.state_data if state else {}),
            },
        )

    @staticmethod
    def _apply_snapshot(device: Device, snapshot: DeviceSnapshot) -> None:
        state = device.state or DeviceState()
        device.state = state
        device.status = snapshot.status
        device.online = snapshot.online
        scalar_fields = {
            "power",
            "brightness",
            "fan_speed",
            "target_temperature",
            "mode",
            "temperature",
            "humidity",
            "energy_usage",
        }
        for field in scalar_fields:
            if field in snapshot.values:
                setattr(state, field, snapshot.values[field])
        state.state_data = {key: value for key, value in snapshot.values.items() if key not in scalar_fields}
