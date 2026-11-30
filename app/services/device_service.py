from app.repositories.contracts import DeviceRepository
from app.schemas import AlertResponse, DeviceCreate, DeviceResponse, DeviceSummary


class DeviceAlreadyExistsError(Exception):
    def __init__(self, device_id: str) -> None:
        self.device_id = device_id
        super().__init__(f"Device '{device_id}' already exists")


class DeviceNotFoundError(Exception):
    def __init__(self, device_id: str) -> None:
        self.device_id = device_id
        super().__init__(f"Device '{device_id}' was not found")


class DeviceService:
    def __init__(self, repository: DeviceRepository) -> None:
        self._repository = repository

    def register_device(self, device: DeviceCreate) -> DeviceResponse:
        if self._repository.get_device(device.device_id) is not None:
            raise DeviceAlreadyExistsError(device.device_id)
        return self._repository.add_device(device)

    def get_device(self, device_id: str) -> DeviceResponse:
        device = self._repository.get_device(device_id)
        if device is None:
            raise DeviceNotFoundError(device_id)
        return device

    def list_devices(self) -> list[DeviceResponse]:
        return self._repository.list_devices()

    def update_status(self, device_id: str, status: str) -> DeviceResponse:
        device = self.get_device(device_id)
        if device.status == status:
            return device

        updated = self._repository.update_status(device_id, status)
        if device.status == "online" and status == "offline":
            self._repository.add_alert(device_id, f"Device {device_id} went offline")
        return updated

    def get_device_summary(self) -> DeviceSummary:
        devices = self._repository.list_devices()
        online_count = sum(device.status == "online" for device in devices)
        return DeviceSummary(
            total_devices=len(devices),
            online_count=online_count,
            offline_count=len(devices) - online_count,
            device_types=sorted({device.device_type for device in devices}),
        )

    def list_alerts(self) -> list[AlertResponse]:
        return self._repository.list_alerts()
