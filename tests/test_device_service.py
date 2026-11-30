import pytest

from app.models import DeviceCreate
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)


def make_device(
    device_id: str = "RTR-101",
    status: str = "online",
    device_type: str = "router",
) -> DeviceCreate:
    return DeviceCreate(
        device_id=device_id,
        name="Branch Router",
        device_type=device_type,
        ip_address="192.168.10.1",
        status=status,
    )


@pytest.fixture
def service() -> DeviceService:
    return DeviceService(InMemoryDeviceRepository())


def test_register_and_list_device(service: DeviceService) -> None:
    created = service.register_device(make_device())

    assert created.device_id == "RTR-101"
    assert service.list_devices() == [created]


def test_duplicate_registration_raises_domain_error(service: DeviceService) -> None:
    service.register_device(make_device())

    with pytest.raises(DeviceAlreadyExistsError):
        service.register_device(make_device())


def test_missing_device_raises_domain_error(service: DeviceService) -> None:
    with pytest.raises(DeviceNotFoundError):
        service.get_device("MISSING-1")


def test_initial_offline_registration_does_not_create_alert(service: DeviceService) -> None:
    service.register_device(make_device(status="offline"))

    assert service.list_alerts() == []


def test_online_to_offline_creates_one_alert(service: DeviceService) -> None:
    service.register_device(make_device())

    service.update_status("RTR-101", "offline")
    service.update_status("RTR-101", "offline")

    alerts = service.list_alerts()
    assert len(alerts) == 1
    assert alerts[0].device_id == "RTR-101"
    assert "offline" in alerts[0].message.lower()
    assert alerts[0].timestamp.tzinfo is not None


def test_online_again_then_offline_creates_a_new_transition_alert(service: DeviceService) -> None:
    service.register_device(make_device())
    service.update_status("RTR-101", "offline")
    service.update_status("RTR-101", "online")
    service.update_status("RTR-101", "offline")

    assert len(service.list_alerts()) == 2


def test_models_reject_ipv6_and_invalid_device_values() -> None:
    with pytest.raises(ValueError):
        DeviceCreate(
            device_id="RTR-102",
            name="Bad address",
            device_type="router",
            ip_address="2001:db8::1",
            status="online",
        )
