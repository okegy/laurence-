from typing import Optional, Dict, Any
from pydantic import BaseModel
from datetime import datetime
from app.models.assignment import AssignmentStatus, DifficultyLevel

class AssignmentBase(BaseModel):
    driver_id: Optional[int] = None
    delivery_id: Optional[int] = None
    difficulty_score: Optional[float] = None
    difficulty_level: Optional[DifficultyLevel] = None
    fairness_score: Optional[float] = None
    base_pay: Optional[float] = None
    difficulty_bonus: Optional[float] = 0.0
    traffic_bonus: Optional[float] = 0.0
    weather_bonus: Optional[float] = 0.0
    fairness_compensation: Optional[float] = 0.0
    final_pay: Optional[float] = None
    explanation: Optional[str] = None
    reasoning_metadata: Optional[Dict[str, Any]] = None

class AssignmentCreate(AssignmentBase):
    driver_id: int
    delivery_id: int
    difficulty_score: float
    difficulty_level: DifficultyLevel
    fairness_score: float
    base_pay: float
    final_pay: float

class AssignmentUpdate(AssignmentBase):
    status: Optional[AssignmentStatus] = None
    accepted_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    actual_duration: Optional[int] = None
    actual_distance: Optional[float] = None
    driver_rating: Optional[float] = None

class AssignmentInDBBase(AssignmentBase):
    id: Optional[int] = None
    status: Optional[AssignmentStatus] = None
    assigned_at: Optional[datetime] = None
    accepted_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    actual_duration: Optional[int] = None
    actual_distance: Optional[float] = None
    driver_rating: Optional[float] = None

    class Config:
        orm_mode = True

class Assignment(AssignmentInDBBase):
    pass

class AssignmentInDB(AssignmentInDBBase):
    pass