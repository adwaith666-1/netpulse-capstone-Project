import asyncio

import pytest

from app.repositories.in_memory_device_repository import InMemoryDeviceRepository
from app.schemas import DeviceCreate
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)
from app.services.probe import simulate_device_probe


def make_device(device_id: str, device_type: str = "router", status: str = "online") -> DeviceCreate:
    return DeviceCreate(
        device_id=device_id,
        name=f"{device_id} test device",
        device_type=device_type,
        ip_address="192.168.10.10",
        status=status,
    )


@pytest.fixture
def service() -> DeviceService:
    return DeviceService(InMemoryDeviceRepository())


def test_empty_summary(service: DeviceService) -> None:
    assert service.get_device_summary().model_dump() == {
        "total_devices": 0,
        "online_count": 0,
        "offline_count": 0,
        "device_types": [],
    }


def test_summary_counts_and_sorts_unique_types(service: DeviceService) -> None:
    service.register_device(make_device("RTR-1", "router"))
    service.register_device(make_device("RTR-2", "router"))
    service.register_device(make_device("SW-1", "switch"))
    service.update_status("RTR-1", "offline")

    summary = service.get_device_summary()

    assert summary.total_devices == 3
    assert summary.online_count == 2
    assert summary.offline_count == 1
    assert summary.device_types == ["router", "switch"]


def test_duplicate_registration_raises_domain_error(service: DeviceService) -> None:
    service.register_device(make_device("RTR-1"))

    with pytest.raises(DeviceAlreadyExistsError):
        service.register_device(make_device("RTR-1"))


def test_missing_device_raises_domain_error(service: DeviceService) -> None:
    with pytest.raises(DeviceNotFoundError):
        service.get_device("MISSING-1")


def test_alert_is_created_only_on_online_to_offline_transition(service: DeviceService) -> None:
    service.register_device(make_device("RTR-1"))

    service.update_status("RTR-1", "offline")
    service.update_status("RTR-1", "offline")
    assert len(service.list_alerts()) == 1

    service.update_status("RTR-1", "online")
    service.update_status("RTR-1", "offline")
    assert len(service.list_alerts()) == 2


def test_simulated_probe_returns_expected_result() -> None:
    result = asyncio.run(simulate_device_probe("RTR-1"))

    assert result == {"device_id": "RTR-1", "reachable": True, "simulated": True}
