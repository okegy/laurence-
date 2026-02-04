"""
Driver schemas
"""

from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime

class DriverCreate(BaseModel):
    user_id: int
    license_number: str
    vehicle_type: str  # bike, car, truck
    vehicle_capacity: Optional[float] = 1.0
    current_location_lat: Optional[float] = None
    current_location_lng: Optional[float] = None
    name: Optional[str] = None
    phone: Optional[str] = None
    license_plate: Optional[str] = None

class DriverUpdate(BaseModel):
    license_number: Optional[str] = None
    vehicle_type: Optional[str] = None
    vehicle_capacity: Optional[float] = None
    current_location_lat: Optional[float] = None
    current_location_lng: Optional[float] = None
    is_available: Optional[bool] = None

class DriverResponse(BaseModel):
    id: int
    user_id: int
    license_number: str
    vehicle_type: str
    vehicle_capacity: Optional[float]
    total_deliveries: int
    total_distance: float
    total_earnings: float
    average_rating: float
    current_workload_score: float
    weekly_workload_score: float
    monthly_workload_score: float
    is_available: bool
    current_location_lat: Optional[float]
    current_location_lng: Optional[float]
    performance_features: Optional[Dict[str, Any]]
    fairness_adjustments: Optional[Dict[str, Any]]
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True