"""Idempotent development seed data for the simulator provider."""

from sqlalchemy import select
from sqlalchemy.orm import Session
from passlib.context import CryptContext

from app.models import ActivityLog, ActivitySource, Device, DeviceState, DeviceStatus, DeviceType, Room, User


SEED_USER_EMAIL = "demo@smart-home.local"
password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def seed_development_home(session: Session) -> bool:
    """Ensure the complete sample home exists. Returns whether any data was added."""
    user = session.scalar(select(User).where(User.email == SEED_USER_EMAIL))
    changed = False
    if user is None:
        user = User(
            email=SEED_USER_EMAIL,
            display_name="Demo Home",
            password_hash=password_context.hash("not-a-login-password"),
        )
        session.add(user)
        session.flush()
        changed = True

    room_specs = {
        "Living Room": "sofa",
        "Bedroom": "bed-double",
        "Kitchen": "cooking-pot",
        "Bathroom": "bath",
    }
    rooms: dict[str, Room] = {}
    for name, icon in room_specs.items():
        room = session.scalar(select(Room).where(Room.owner_id == user.id, Room.name == name))
        if room is None:
            room = Room(owner_id=user.id, name=name, icon=icon)
            session.add(room)
            changed = True
        rooms[name] = room
    session.flush()

    sample_devices = [
        _device(rooms["Living Room"], "living-room-light", "Living Room Light", DeviceType.LIGHT, {"power": True, "brightness": True}, power=False, brightness=65, floor_plan={"x": 23, "y": 36}),
        _device(rooms["Living Room"], "living-room-fan", "Living Room Fan", DeviceType.FAN, {"power": True, "speed": [1, 2, 3]}, power=True, fan_speed=1, floor_plan={"x": 68, "y": 66}),
        _device(rooms["Living Room"], "living-room-sensor", "Living Room Sensor", DeviceType.TEMPERATURE_SENSOR, {"temperature": True, "humidity": True}, temperature=25.1, humidity=48.0, floor_plan={"x": 77, "y": 24}),
        _device(rooms["Bedroom"], "bedroom-light", "Bedroom Light", DeviceType.LIGHT, {"power": True, "brightness": True}, power=True, brightness=45, floor_plan={"x": 24, "y": 28}),
        _device(rooms["Bedroom"], "bedroom-fan", "Bedroom Fan", DeviceType.FAN, {"power": True, "speed": [1, 2, 3]}, power=False, fan_speed=1, floor_plan={"x": 70, "y": 48}, online=False),
        _device(rooms["Bedroom"], "bedroom-ac", "Bedroom AC", DeviceType.AC, {"power": True, "target_temperature": {"min": 16, "max": 30}, "mode": ["cool", "dry", "fan"]}, power=True, target_temperature=22.0, mode="cool", floor_plan={"x": 45, "y": 76}),
        _device(rooms["Bedroom"], "bedroom-sensor", "Bedroom Sensor", DeviceType.TEMPERATURE_SENSOR, {"temperature": True, "humidity": True}, temperature=24.3, humidity=51.0, floor_plan={"x": 82, "y": 22}),
        _device(rooms["Kitchen"], "kitchen-light", "Kitchen Light", DeviceType.LIGHT, {"power": True, "brightness": True}, power=True, brightness=80, floor_plan={"x": 28, "y": 67}),
        _device(rooms["Kitchen"], "kitchen-plug", "Kitchen Smart Plug", DeviceType.SMART_PLUG, {"power": True, "energy_usage": True}, power=False, energy_usage=0.2, floor_plan={"x": 70, "y": 29}),
        _device(rooms["Bathroom"], "bathroom-light", "Bathroom Light", DeviceType.LIGHT, {"power": True, "brightness": True}, power=False, brightness=60, floor_plan={"x": 30, "y": 40}, online=False),
    ]
    for sample in sample_devices:
        existing = session.scalar(
            select(Device).where(Device.room_id == sample.room_id, Device.provider_device_id == sample.provider_device_id)
        )
        if existing is None:
            session.add(sample)
            changed = True
        else:
            changed = _update_device(existing, sample) or changed
    session.flush()
    if changed:
        session.add(
            ActivityLog(
                user_id=user.id,
                source=ActivitySource.SYSTEM,
                action="seed_home",
                summary="Sample virtual home was provisioned.",
                details={"room_count": len(rooms), "device_count": len(sample_devices)},
            )
        )
    session.commit()
    return changed


def _update_device(device: Device, sample: Device) -> bool:
    """Reconcile prior development seed runs with the current sample definition."""
    changed = False
    for field in ("name", "device_type", "status", "online", "capabilities"):
        value = getattr(sample, field)
        if getattr(device, field) != value:
            setattr(device, field, value)
            changed = True

    if device.state is None:
        device.state = DeviceState()
        changed = True
    assert sample.state is not None
    for field in (
        "power", "brightness", "fan_speed", "target_temperature", "mode",
        "temperature", "humidity", "energy_usage", "state_data",
    ):
        value = getattr(sample.state, field)
        if getattr(device.state, field) != value:
            setattr(device.state, field, value)
            changed = True
    return changed


def _device(
    room: Room,
    provider_device_id: str,
    name: str,
    device_type: DeviceType,
    capabilities: dict[str, object],
    online: bool = True,
    **state_values: bool | float | int | str | dict[str, int] | None,
) -> Device:
    power = state_values.get("power")
    status = DeviceStatus.UNKNOWN if device_type is DeviceType.TEMPERATURE_SENSOR else (DeviceStatus.ON if power else DeviceStatus.OFF)
    floor_plan = state_values.pop("floor_plan", None)
    device = Device(
        room_id=room.id,
        provider_device_id=provider_device_id,
        name=name,
        device_type=device_type,
        status=status,
        online=online,
        capabilities=capabilities,
    )
    device.state = DeviceState(state_data={"floor_plan": floor_plan} if floor_plan else {}, **state_values)
    return device
