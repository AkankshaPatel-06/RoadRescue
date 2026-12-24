
from app.schemas.service import ServiceResponse
from pydantic import BaseModel, ConfigDict, Field


class NearbyMechanicSearch(BaseModel):

    latitude: float = Field(
        ge=-90,
        le=90
    )

    longitude: float = Field(
        ge=-180,
        le=180
    )

    radius_km: float = Field(
        default=10,
        gt=0,
        le=100
    )

    service_name: str | None = Field(
        default=None,
        max_length=100
    )

    limit: int = Field(
        default=20,
        ge=1,
        le=50
    )

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )


class NearbyMechanicResponse(BaseModel):

    id: int
    workshop_name: str | None
    experience_years: int | None
    address: str | None

    latitude: float
    longitude: float

    is_available: bool
    distance_km: float

    services: list[ServiceResponse]

    model_config = ConfigDict(
        from_attributes=True
    )


class MechanicCreate(BaseModel):

    workshop_name: str | None = Field(
        default=None,
        max_length=150
    )

    experience_years: int = Field(
        default=0,
        ge=0
    )

    address: str | None = Field(
        default=None,
        max_length=255
    )

    latitude: float | None = Field(
        default=None,
        ge=-90,
        le=90
    )

    longitude: float | None = Field(
        default=None,
        ge=-180,
        le=180
    )

    model_config = ConfigDict(extra="forbid")


class MechanicUpdate(MechanicCreate):
    pass


class MechanicAvailability(BaseModel):
    is_available: bool

    model_config = ConfigDict(extra="forbid")


class MechanicResponse(BaseModel):

    id: int
    user_id: int
    workshop_name: str | None
    experience_years: int | None
    address: str | None
    latitude: float | None
    longitude: float | None
    is_available: bool | None

    model_config = ConfigDict(from_attributes=True)

