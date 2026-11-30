import tempfile
from pathlib import Path

from app.db import models
from app.db.database import Base, create_database
from app.db.models import DeviceRow


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="netpulse-crud-") as temp_dir:
        database_path = Path(temp_dir) / "crud_demo.db"
        engine, session_factory = create_database(f"sqlite:///{database_path}")
        Base.metadata.create_all(bind=engine)

        with session_factory() as session:
            device = DeviceRow(
                device_id="CRUD-DEMO-1",
                name="Temporary Demo Router",
                device_type="router",
                ip_address="192.0.2.10",
                status="online",
            )
            session.add(device)
            session.commit()
            print(f"Create: added {device.device_id}")

            found = session.get(DeviceRow, "CRUD-DEMO-1")
            print(f"Read: found {found.device_id} ({found.status})")

            found.status = "offline"
            session.commit()
            print(f"Update: changed {found.device_id} to {found.status}")

            session.delete(found)
            session.commit()
            print(f"Delete: removed {found.device_id} from the temporary demo database")

        engine.dispose()


if __name__ == "__main__":
    main()