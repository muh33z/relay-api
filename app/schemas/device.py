from pydantic import BaseModel, ConfigDict
from datetime import datetime
from uuid import UUID
from typing import Optional

class DeviceBase(BaseModel):
    nickname: str
    browser: str
    os: str


class DeviceRead(DeviceBase):
    id: UUID
    last_seen_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DeviceUpdate(BaseModel):
    nickname: Optional[str] = None