
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

from app.models.assistance_request import RequestStatus


class AssistanceRequestCreate(BaseModel):
    vehicle_id: int
    problem_description: str = Field(min_length=5)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


class AssistanceRequestResponse(BaseModel):
    id: int
    customer_id: int
    vehicle_id: int
    mechanic_id: int | None
    problem_description: str
    latitude: float
    longitude: float
    status: RequestStatus
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
