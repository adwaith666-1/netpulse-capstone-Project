from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import AlertRow, DeviceRow
from app.schemas import AlertResponse, DeviceCreate, DeviceResponse


class SQLAlchemyDeviceRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add_device(self, device: DeviceCreate) -> DeviceResponse:
        row = DeviceRow(**device.model_dump())
        self._session.add(row)
        self._session.flush()
        return DeviceResponse.model_validate(row)

    def get_device(self, device_id: str) -> DeviceResponse | None:
        row = self._session.get(DeviceRow, device_id)
        return DeviceResponse.model_validate(row) if row else None

    def list_devices(self) -> list[DeviceResponse]:
        rows = self._session.scalars(select(DeviceRow).order_by(DeviceRow.device_id)).all()
        return [DeviceResponse.model_validate(row) for row in rows]

    def update_status(self, device_id: str, status: str) -> DeviceResponse:
        row = self._session.get(DeviceRow, device_id)
        if row is None:
            raise RuntimeError("Device must be checked before its status is updated")
        row.status = status
        self._session.flush()
        return DeviceResponse.model_validate(row)

    def add_alert(self, device_id: str, message: str) -> AlertResponse:
        row = AlertRow(device_id=device_id, message=message)
        self._session.add(row)
        self._session.flush()
        return self._to_alert_response(row)

    def list_alerts(self) -> list[AlertResponse]:
        rows = self._session.scalars(select(AlertRow).order_by(AlertRow.id)).all()
        return [self._to_alert_response(row) for row in rows]

    @staticmethod
    def _to_alert_response(row: AlertRow) -> AlertResponse:
        return AlertResponse(
            id=row.id,
            device_id=row.device_id,
            message=row.message,
            timestamp=row.timestamp.isoformat(),
        )
