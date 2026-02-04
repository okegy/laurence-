from typing import Optional, Dict, Any
from pydantic import BaseModel
from datetime import datetime
from app.models.delivery import DeliveryStatus, DeliveryPriority

class DeliveryBase(BaseModel):
    pickup_address: Optional[str] = None
    pickup_latitude: Optional[float] = None
    pickup_longitude: Optional[float] = None
    delivery_address: Optional[str] = None
    delivery_latitude: Optional[float] = None
    delivery_longitude: Optional[float] = None
    package_weight: Optional[float] = None
    package_dimensions: Optional[Dict[str, float]] = None
    package_value: Optional[float] = None
    special_instructions: Optional[str] = None
    estimated_distance: Optional[float] = None
    estimated_duration: Optional[int] = None
    delivery_window_start: Optional[datetime] = None
    delivery_window_end: Optional[datetime] = None
    priority: Optional[DeliveryPriority] = DeliveryPriority.NORMAL
    pickup_floor: Optional[int] = 0
    delivery_floor: Optional[int] = 0
    has_elevator_pickup: Optional[bool] = True
    has_elevator_delivery: Optional[bool] = True
    customer_name: Optional[str] = None
    customer_phone: Optional[str] = None

class DeliveryCreate(DeliveryBase):
    pickup_address: str
    pickup_latitude: float
    pickup_longitude: float
    delivery_address: str
    delivery_latitude: float
    delivery_longitude: float
    package_weight: float
    estimated_distance: float
    estimated_duration: int
    customer_name: str
    customer_phone: str

class DeliveryUpdate(DeliveryBase):
    status: Optional[DeliveryStatus] = None

class DeliveryInDBBase(DeliveryBase):
    id: Optional[int] = None
    status: Optional[DeliveryStatus] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        orm_mode = True

class Delivery(DeliveryInDBBase):
    pass

class DeliveryInDB(DeliveryInDBBase):
    pass