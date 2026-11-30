from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class DeviceCreate(BaseModel):
    device_id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")
    name: str = Field(min_length=1, max_length=120)
    device_type: str = Field(min_length=1, max_length=40)
    ip_address: str = Field(min_length=1, max_length=45)
    status: Literal["online", "offline"] = "online"


class DeviceStatusUpdate(BaseModel):
    status: Literal["online", "offline"]


class DeviceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    device_id: str
    name: str
    device_type: str
    ip_address: str
    status: Literal["online", "offline"]


class DeviceSummary(BaseModel):
    total_devices: int
    online_count: int
    offline_count: int
    device_types: list[str]


class AlertResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    device_id: str
    message: str
    timestamp: datetime


class ProbeResponse(BaseModel):
    device_id: str
    reachable: bool
    simulated: bool
