from typing import TYPE_CHECKING
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, JSON, Enum, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.db.base_class import Base

if TYPE_CHECKING:
    from .driver import Driver  # noqa: F401
    from .delivery import Delivery  # noqa: F401

class AssignmentStatus(str, enum.Enum):
    ASSIGNED = "assigned"
    ACCEPTED = "accepted"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class DifficultyLevel(str, enum.Enum):
    L1 = "L1"  # Easy
    L2 = "L2"  # Moderate
    L3 = "L3"  # Hard
    L4 = "L4"  # Extreme

class Assignment(Base):
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign keys
    driver_id = Column(Integer, ForeignKey("driver.id"), nullable=False)
    delivery_id = Column(Integer, ForeignKey("delivery.id"), nullable=False)
    
    # Assignment details
    status = Column(Enum(AssignmentStatus), default=AssignmentStatus.ASSIGNED)
    assigned_at = Column(DateTime(timezone=True), server_default=func.now())
    accepted_at = Column(DateTime(timezone=True), nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Difficulty and fairness scoring
    difficulty_score = Column(Float, nullable=False)  # 0.0 to 1.0
    difficulty_level = Column(Enum(DifficultyLevel), nullable=False)
    fairness_score = Column(Float, nullable=False)  # 0.0 to 1.0
    
    # Pay calculation
    base_pay = Column(Float, nullable=False)
    difficulty_bonus = Column(Float, default=0.0)
    traffic_bonus = Column(Float, default=0.0)
    weather_bonus = Column(Float, default=0.0)
    fairness_compensation = Column(Float, default=0.0)
    final_pay = Column(Float, nullable=False)
    
    # Explanation and metadata
    explanation = Column(Text, nullable=True)
    reasoning_metadata = Column(JSON, nullable=True)
    
    # Actual vs estimated metrics (filled after completion)
    actual_duration = Column(Integer, nullable=True)  # in minutes
    actual_distance = Column(Float, nullable=True)  # in km
    driver_rating = Column(Float, nullable=True)  # 1-5 stars
    
    # Relationships
    driver = relationship("Driver", back_populates="assignments")
    delivery = relationship("Delivery", back_populates="assignment")