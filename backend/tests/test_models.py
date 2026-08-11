from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session

from app.db.base import Base
from app.models import Automation, Device, DeviceState, Room, User
from app.services.seed import seed_development_home


def test_metadata_includes_core_and_automation_tables() -> None:
    assert set(Base.metadata.tables) == {"users", "rooms", "devices", "device_states", "activity_logs", "automations"}


def test_core_model_relationships_are_wired() -> None:
    assert User.rooms.property.mapper.class_ is Room
    assert Room.devices.property.mapper.class_ is Device
    assert Device.state.property.mapper.class_ is DeviceState
    assert Automation.device.property.mapper.class_ is Device


def test_seed_creates_initial_home_once() -> None:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        assert seed_development_home(session) is True
        assert session.scalar(select(func.count()).select_from(Room)) == 4
        assert session.scalar(select(func.count()).select_from(Device)) == 10
        assert seed_development_home(session) is False


def test_seeded_devices_have_dashboard_states_and_positions() -> None:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        seed_development_home(session)
        devices = session.scalars(select(Device)).all()

        assert len(devices) == 10
        assert sum(device.online for device in devices) == 8
        assert all(device.room_id is not None for device in devices)
        assert all(device.capabilities for device in devices)
        assert all(device.state and device.state.state_data.get("floor_plan") for device in devices)
