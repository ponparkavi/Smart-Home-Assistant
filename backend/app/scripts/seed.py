from sqlalchemy import func, select

from app.db.session import SessionLocal
from app.models import Device, Room
from app.services.seed import seed_development_home


def main() -> None:
    with SessionLocal() as session:
        rooms_before = session.scalar(select(func.count()).select_from(Room)) or 0
        devices_before = session.scalar(select(func.count()).select_from(Device)) or 0
        changed = seed_development_home(session)
        rooms_after = session.scalar(select(func.count()).select_from(Room)) or 0
        devices_after = session.scalar(select(func.count()).select_from(Device)) or 0
    print(
        f"Seed complete: added {rooms_after - rooms_before} rooms and {devices_after - devices_before} devices "
        f"(database totals: {rooms_after} rooms, {devices_after} devices; data {'updated' if changed else 'already current'})."
    )


if __name__ == "__main__":
    main()
