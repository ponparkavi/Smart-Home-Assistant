from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi import FastAPI
from fastapi.testclient import TestClient
from uuid import UUID

from app.db.base import Base
from app.devices.errors import InvalidDeviceCommandError, UnsupportedDeviceCommandError
from app.devices.provider import DeviceCommand
from app.devices.simulator import SimulatorDeviceProvider
from app.models import ActivityLog, Device, DeviceState
from app.services.device_service import DeviceService
from app.services.seed import seed_development_home


def test_simulator_supports_each_initial_device_type() -> None:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        seed_development_home(session)
        service = DeviceService(session, SimulatorDeviceProvider())
        devices = service.synchronize_all()

        assert {device.device_type.value for device in devices} == {
            "light",
            "fan",
            "ac",
            "temperature_sensor",
            "smart_plug",
        }
        assert all(device.state is not None for device in devices)


def test_simulator_command_flows_through_service_and_persists_state_and_activity() -> None:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        seed_development_home(session)
        light = session.scalar(select(Device).where(Device.provider_device_id == "living-room-light"))
        assert light is not None

        device = DeviceService(session, SimulatorDeviceProvider()).execute(
            light.id, DeviceCommand(action="set_brightness", value=80)
        )

        assert device.state is not None
        assert device.state.brightness == 80
        assert device.status.value == "off"
        assert session.scalar(select(func.count()).select_from(DeviceState)) == 10
        assert session.scalar(select(func.count()).select_from(ActivityLog)) == 2


def test_simulator_rejects_incompatible_or_invalid_commands() -> None:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        seed_development_home(session)
        sensor = session.scalar(select(Device).where(Device.provider_device_id == "bedroom-sensor"))
        light = session.scalar(select(Device).where(Device.provider_device_id == "bedroom-light"))
        assert sensor is not None and light is not None
        service = DeviceService(session, SimulatorDeviceProvider())

        try:
            service.execute(sensor.id, DeviceCommand(action="turn_on"))
        except UnsupportedDeviceCommandError:
            pass
        else:
            raise AssertionError("Temperature sensor unexpectedly accepted turn_on.")

        try:
            service.execute(light.id, DeviceCommand(action="set_brightness", value=101))
        except InvalidDeviceCommandError:
            pass
        else:
            raise AssertionError("Light unexpectedly accepted invalid brightness.")


def test_fastapi_to_service_to_simulator_to_database_flow() -> None:
    engine = create_engine(
        "sqlite+pysqlite:///:memory:", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine)
    with session_factory() as session:
        seed_development_home(session)
        fan = session.scalar(select(Device).where(Device.provider_device_id == "living-room-fan"))
        assert fan is not None
        fan_id = fan.id

    app = FastAPI()
    provider = SimulatorDeviceProvider()

    @app.post("/devices/{device_id}/sync")
    def synchronize_device(device_id: str) -> dict[str, object]:
        with session_factory() as session:
            device = DeviceService(session, provider).synchronize(UUID(device_id))
            return {"id": str(device.id), "online": device.online, "speed": device.state.fan_speed if device.state else None}

    response = TestClient(app).post(f"/devices/{fan_id}/sync")

    assert response.status_code == 200
    assert response.json() == {"id": str(fan_id), "online": True, "speed": 1}
