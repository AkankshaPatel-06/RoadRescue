
from pydantic import BaseModel, ConfigDict, Field


class CustomerCreate(BaseModel):
    address: str | None = None
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)


class CustomerResponse(BaseModel):
    id: int
    user_id: int
    address: str | None
    latitude: float | None
    longitude: float | None

    model_config = ConfigDict(from_attributes=True)
