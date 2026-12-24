
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator
)


class VehicleCreate(BaseModel):

    vehicle_type: str = Field(
        min_length=2,
        max_length=50
    )

    brand: str = Field(
        min_length=1,
        max_length=100
    )

    model: str = Field(
        min_length=1,
        max_length=100
    )

    registration_number: str = Field(
        min_length=1,
        max_length=30
    )

    fuel_type: str | None = Field(
        default=None,
        max_length=30
    )

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    @field_validator("registration_number")
    @classmethod
    def normalize_registration_number(cls, value: str):
        return value.upper()


class VehicleUpdate(VehicleCreate):
    pass


class VehicleResponse(BaseModel):

    id: int
    customer_id: int
    vehicle_type: str
    brand: str
    model: str
    registration_number: str
    fuel_type: str | None

    model_config = ConfigDict(from_attributes=True)
