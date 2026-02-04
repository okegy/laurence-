"""
Delivery schemas
"""

from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.delivery import DeliveryStatus, DeliveryPriority

class DeliveryCreate(BaseModel):
    pickup_address: str
    pickup_lat: float
    pickup_lng: float
    delivery_address: str
    delivery_lat: float
    delivery_lng: float
    customer_name: Optional[str] = None
    customer_phone: Optional[str] = None
    package_weight: Optional[float] = 1.0
    package_value: Optional[float] = 0.0
    special_instructions: Optional[str] = None
    requested_pickup_time: Optional[datetime] = None
    requested_delivery_time: Optional[datetime] = None
    priority: Optional[DeliveryPriority] = DeliveryPriority.NORMAL
    auto_assign: bool = False

class DeliveryUpdate(BaseModel):
    status: DeliveryStatus

class DeliveryAssignment(BaseModel):
    driver_ids: Optional[List[int]] = None  # If None, consider all available drivers

class DeliveryResponse(BaseModel):
    id: int
    driver_id: Optional[int]
    route_id: Optional[int]
    pickup_address: str
    pickup_lat: float
    pickup_lng: float
    delivery_address: str
    delivery_lat: float
    delivery_lng: float
    customer_name: Optional[str]
    customer_phone: Optional[str]
    package_weight: Optional[float]
    package_value: Optional[float]
    special_instructions: Optional[str]
    requested_pickup_time: Optional[datetime]
    requested_delivery_time: Optional[datetime]
    estimated_duration: Optional[int]
    status: DeliveryStatus
    priority: DeliveryPriority
    base_distance: Optional[float]
    estimated_difficulty: Optional[float]
    traffic_factor: Optional[float]
    weather_factor: Optional[float]
    final_difficulty_score: Optional[float]
    base_pay: Optional[float]
    difficulty_bonus: Optional[float]
    fairness_adjustment: Optional[float]
    total_pay: Optional[float]
    ml_effort_prediction: Optional[float]
    ml_confidence: Optional[float]
    shap_explanation: Optional[Dict[str, Any]]
    created_at: datetime
    assigned_at: Optional[datetime]
    picked_up_at: Optional[datetime]
    delivered_at: Optional[datetime]

    class Config:
        from_attributes = True

class AssignmentResult(BaseModel):
    delivery_id: int
    driver_id: int
    fairness_score: float
    pay_amount: float
    explanation: str
    alternative_options: List[Dict[str, Any]]