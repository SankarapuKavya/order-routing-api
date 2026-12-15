
from pydantic import BaseModel, Field, ConfigDict
from typing import Literal


class OrderCreate(BaseModel):
    order_id: str = Field(min_length=1)
    customer: str = Field(min_length=1)

    pickup_lat: float = Field(ge=-90, le=90)
    pickup_lon: float = Field(ge=-180, le=180)

    drop_lat: float = Field(ge=-90, le=90)
    drop_lon: float = Field(ge=-180, le=180)

    weight_kg: int = Field(gt=0)
    volume_m3: float = Field(gt=0)

    temp_controlled: bool
    hazmat: bool

    priority: Literal["standard", "express"]


class DriverResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    driver_id: str
    name: str
    licence_class: str
    hazmat_certified: bool
    depot: str
    hours_driven_today: float
    on_duty: bool
    rating: float


class TruckResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    truck_id: str
    type: str
    capacity_kg: int
    capacity_m3: float
    gvw_kg: int
    refrigerated: bool
    hazmat_approved: bool
    depot: str
    status: str


class AssignmentResponse(BaseModel):
    order_id: str
    status: str
    driver_id: str
    truck_id: str
    distance_km: float
    estimated_hours: float
    reason: str
