from typing import TYPE_CHECKING
from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base_class import Base

if TYPE_CHECKING:
    from .driver import Driver  # noqa: F401

class FairnessMetric(Base):
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign key
    driver_id = Column(Integer, ForeignKey("driver.id"), nullable=False)
    
    # Time period for metrics
    period_start = Column(DateTime(timezone=True), nullable=False)
    period_end = Column(DateTime(timezone=True), nullable=False)
    
    # Workload metrics (last 7 days)
    total_assignments = Column(Integer, default=0)
    total_distance = Column(Float, default=0.0)  # km
    total_duration = Column(Integer, default=0)  # minutes
    total_earnings = Column(Float, default=0.0)
    
    # Difficulty distribution
    l1_count = Column(Integer, default=0)  # Easy deliveries
    l2_count = Column(Integer, default=0)  # Moderate deliveries
    l3_count = Column(Integer, default=0)  # Hard deliveries
    l4_count = Column(Integer, default=0)  # Extreme deliveries
    
    # Fairness scores
    average_difficulty = Column(Float, default=0.0)  # 0.0 to 1.0
    extreme_route_count = Column(Integer, default=0)  # L3 + L4 count
    fatigue_score = Column(Float, default=0.0)  # 0.0 to 1.0
    fairness_index = Column(Float, default=1.0)  # 0.0 to 1.0 (1.0 = perfectly fair)
    
    # Additional metrics
    consecutive_difficult_days = Column(Integer, default=0)
    rest_periods = Column(Integer, default=0)
    overtime_hours = Column(Float, default=0.0)
    
    # Metadata for calculations
    calculation_metadata = Column(JSON, nullable=True)
    
    # Timestamps
    calculated_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    driver = relationship("Driver", back_populates="fairness_metrics")