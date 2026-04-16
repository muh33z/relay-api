from pydantic import BaseModel, HttpUrl, ConfigDict
from datetime import datetime
from uuid import UUID
from typing import List, Optional
from enum import Enum


class LinkStatus(str, Enum):
    PENDING = 'pending'
    OPENED = 'opened'


class LinkCreate(BaseModel):
    url: HttpUrl
    title: Optional[str] = None
    target_ids: List[UUID]


class LinkRead(BaseModel):
    id: UUID
    url: str
    title: Optional[str] = None
    favicon_url: Optional[str] = None
    sender_id: Optional[UUID] = None
    target_id: UUID
    status: LinkStatus
    created_at: datetime
    opened_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)