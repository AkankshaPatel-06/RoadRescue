

from pydantic import BaseModel, ConfigDict, Field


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

