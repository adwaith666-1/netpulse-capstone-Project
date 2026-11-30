from datetime import datetime, timezone

from app.schemas import AlertResponse, DeviceCreate, DeviceResponse


class InMemoryDeviceRepository:
    def __init__(self) -> None:
        self._devices: dict[str, DeviceResponse] = {}
        self._alerts: list[AlertResponse] = []
        self._next_alert_id = 1

    def add_device(self, device: DeviceCreate) -> DeviceResponse:
        saved = DeviceResponse.model_validate(device)
        self._devices[saved.device_id] = saved
        return saved.model_copy()

    def get_device(self, device_id: str) -> DeviceResponse | None:
        device = self._devices.get(device_id)
        return device.model_copy() if device else None

    def list_devices(self) -> list[DeviceResponse]:
        return [device.model_copy() for device in self._devices.values()]

    def update_status(self, device_id: str, status: str) -> DeviceResponse:
        updated = self._devices[device_id].model_copy(update={"status": status})
        self._devices[device_id] = updated
        return updated.model_copy()

    def add_alert(self, device_id: str, message: str) -> AlertResponse:
        alert = AlertResponse(
            id=self._next_alert_id,
            device_id=device_id,
            message=message,
            timestamp=datetime.now(timezone.utc).isoformat(),
        )
        self._next_alert_id += 1
        self._alerts.append(alert)
        return alert.model_copy()

    def list_alerts(self) -> list[AlertResponse]:
        return [alert.model_copy() for alert in self._alerts]
