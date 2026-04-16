from app.schemas import device
from pydantic import BaseModel
from uuid import UUID


class PairingCodeResponse(BaseModel):
    code: str


class PairingClaimRequest(BaseModel):
    code: str
    nickname: str
    browser: str
    os: str


class PairingClaimResponse(BaseModel):
    device_id: UUID
    device_secret: str
    username: str