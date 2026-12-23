
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ServiceCreate(BaseModel):
    service_name: str = Field(min_length=2, max_length=100)
    description: str | None = None
    estimated_price: Decimal | None = Field(default=None, ge=0)


class ServiceResponse(BaseModel):
    id: int
    mechanic_id: int
    service_name: str
    description: str | None
    estimated_price: Decimal | None

    model_config = ConfigDict(from_attributes=True)
