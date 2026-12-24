
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ServiceCreate(BaseModel):

    service_name: str = Field(
        min_length=2,
        max_length=100
    )

    description: str | None = Field(
        default=None,
        max_length=2000
    )

    estimated_price: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=10,
        decimal_places=2
    )

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )


class ServiceUpdate(ServiceCreate):
    pass


class ServiceResponse(BaseModel):

    id: int
    mechanic_id: int
    service_name: str
    description: str | None
    estimated_price: Decimal | None

    model_config = ConfigDict(
        from_attributes=True
    )

