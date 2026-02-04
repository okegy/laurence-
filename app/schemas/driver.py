from typing import Optional
from pydantic import BaseModel
from datetime import datetime
from app.models.driver import VehicleType, DriverStatus

class DriverBase(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    vehicle_type: Optional[VehicleType] = None
    license_plate: Optional[str] = None
    current_latitude: Optional[float] = None
    current_longitude: Optional[float] = None
    status: Optional[DriverStatus] = DriverStatus.OFFLINE

class DriverCreate(DriverBase):
    name: str
    phone: str
    vehicle_type: VehicleType
    user_id: int

class DriverUpdate(DriverBase):
    pass

class DriverInDBBase(DriverBase):
    id: Optional[int] = None
    user_id: Optional[int] = None
    is_verified: Optional[bool] = None
    rating: Optional[float] = None
    total_deliveries: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        orm_mode = True

class Driver(DriverInDBBase):
    pass

class DriverInDB(DriverInDBBase):
    pass