"""
Route schemas
"""

from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.route import RouteStatus

class RouteOptimization(BaseModel):
    delivery_ids: Optional[List[int]] = None  # If None, optimize all pending deliveries
    max_deliveries_per_route: Optional[int] = 10
    prioritize_fairness: bool = True

class RouteCreate(BaseModel):
    driver_id: int
    name: Optional[str] = None
    delivery_ids: List[int]

class RouteResponse(BaseModel):
    id: int
    driver_id: int
    name: Optional[str]
    status: RouteStatus
    total_distance: Optional[float]
    estimated_duration: Optional[int]
    total_deliveries: int
    average_difficulty: Optional[float]
    workload_score: Optional[float]
    fairness_score: Optional[float]
    optimization_algorithm: Optional[str]
    optimization_parameters: Optional[Dict[str, Any]]
    alternative_assignments: Optional[Dict[str, Any]]
    total_base_pay: Optional[float]
    total_bonuses: Optional[float]
    total_pay: Optional[float]
    assignment_explanation: Optional[str]
    fairness_justification: Optional[str]
    created_at: datetime
    started_at: Optional[datetime]
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True