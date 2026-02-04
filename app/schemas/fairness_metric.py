from typing import Optional, Dict, Any
from pydantic import BaseModel
from datetime import datetime

class FairnessMetricBase(BaseModel):
    driver_id: Optional[int] = None
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None
    total_assignments: Optional[int] = 0
    total_distance: Optional[float] = 0.0
    total_duration: Optional[int] = 0
    total_earnings: Optional[float] = 0.0
    l1_count: Optional[int] = 0
    l2_count: Optional[int] = 0
    l3_count: Optional[int] = 0
    l4_count: Optional[int] = 0
    average_difficulty: Optional[float] = 0.0
    extreme_route_count: Optional[int] = 0
    fatigue_score: Optional[float] = 0.0
    fairness_index: Optional[float] = 1.0
    consecutive_difficult_days: Optional[int] = 0
    rest_periods: Optional[int] = 0
    overtime_hours: Optional[float] = 0.0
    calculation_metadata: Optional[Dict[str, Any]] = None

class FairnessMetricCreate(FairnessMetricBase):
    driver_id: int
    period_start: datetime
    period_end: datetime

class FairnessMetricInDBBase(FairnessMetricBase):
    id: Optional[int] = None
    calculated_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        orm_mode = True

class FairnessMetric(FairnessMetricInDBBase):
    pass

class FairnessMetricInDB(FairnessMetricInDBBase):
    pass