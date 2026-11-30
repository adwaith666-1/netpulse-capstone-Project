import pytest
from fastapi import Request
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.database import get_session
from app.db.models import AlertRow, DeviceRow
from app.main import create_app
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository


def make_test_app(database_url: str):
    application = create_app(database_url)

    def override_get_session():
        session: Session = application.state.session_factory()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    application.dependency_overrides[get_session] = override_get_session
    return application


@pytest.fixture
def client_and_app(tmp_path):
    database_url = f"sqlite:///{tmp_path / 'netpulse_test.db'}"
    application = make_test_app(database_url)
    with TestClient(application) as client:
        yield application, client
    application.dependency_overrides.clear()


def create_device_payload(device_id: str, device_type: str = "router") -> dict[str, str]:
    return {
        "device_id": device_id,
        "name": f"{device_id} test device",
        "device_type": device_type,
        "ip_address": "192.168.10.10",
        "status": "online",
    }


def test_crud_summary_alert_and_probe_workflow(client_and_app):
    _, client = client_and_app
    assert client.post("/devices", json=create_device_payload("RTR-1")).status_code == 201
    assert client.post("/devices", json=create_device_payload("SW-1", "switch")).status_code == 201

    summary = client.get("/devices/summary").json()
    assert summary == {
        "total_devices": 2,
        "online_count": 2,
        "offline_count": 0,
        "device_types": ["router", "switch"],
    }

    assert client.patch("/devices/RTR-1/status", json={"status": "offline"}).status_code == 200
    assert len(client.get("/alerts").json()) == 1
    assert client.patch("/devices/RTR-1/status", json={"status": "offline"}).status_code == 200
    assert len(client.get("/alerts").json()) == 1

    probe = client.get("/devices/RTR-1/probe").json()
    assert probe == {"device_id": "RTR-1", "reachable": True, "simulated": True}
    assert client.get("/devices/RTR-1").json()["status"] == "offline"
    assert len(client.get("/alerts").json()) == 1


def test_domain_errors_and_validation_are_unchanged(client_and_app):
    _, client = client_and_app
    device = create_device_payload("RTR-1")

    assert client.post("/devices", json=device).status_code == 201
    assert client.post("/devices", json=device).status_code == 409
    assert client.get("/devices/MISSING-1").status_code == 404
    assert client.patch("/devices/RTR-1/status", json={"status": "unknown"}).status_code == 422


def test_get_session_rolls_back_status_and_alert_together(client_and_app):
    application, client = client_and_app
    assert client.post("/devices", json=create_device_payload("RTR-ROLLBACK")).status_code == 201
    request = Request({"type": "http", "app": application})
    session_dependency = get_session(request)
    session: Session = next(session_dependency)
    repository = SQLAlchemyDeviceRepository(session)

    repository.update_status("RTR-ROLLBACK", "offline")
    repository.add_alert("RTR-ROLLBACK", "test rollback alert")
    with pytest.raises(RuntimeError, match="test failure"):
        session_dependency.throw(RuntimeError("test failure before commit"))

    with application.state.session_factory() as verification_session:
        device = verification_session.get(DeviceRow, "RTR-ROLLBACK")
        alerts = verification_session.scalars(
            select(AlertRow).where(AlertRow.device_id == "RTR-ROLLBACK")
        ).all()
        assert device.status == "online"
        assert alerts == []


def test_data_persists_across_application_restarts(tmp_path):
    database_url = f"sqlite:///{tmp_path / 'persistent_test.db'}"
    first_app = make_test_app(database_url)
    with TestClient(first_app) as first_client:
        assert first_client.post("/devices", json=create_device_payload("RTR-PERSIST")).status_code == 201
        assert first_client.patch(
            "/devices/RTR-PERSIST/status", json={"status": "offline"}
        ).status_code == 200

    second_app = make_test_app(database_url)
    with TestClient(second_app) as second_client:
        assert second_client.get("/devices/RTR-PERSIST").json()["status"] == "offline"
        assert len(second_client.get("/alerts").json()) == 1
    second_app.dependency_overrides.clear()
    first_app.dependency_overrides.clear()
