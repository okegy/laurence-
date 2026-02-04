"""
Route model for tracking delivery routes and optimization
"""

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, JSON, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from app.db.database import Base

class RouteStatus(str, enum.Enum):
    PLANNED = "planned"
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class Route(Base):
    __tablename__ = "routes"

    id = Column(Integer, primary_key=True, index=True)
    
    # Route Assignment
    driver_id = Column(Integer, ForeignKey("drivers.id"), nullable=False)
    
    # Route Metadata
    name = Column(String)  # e.g., "Route A - Downtown"
    status = Column(Enum(RouteStatus), default=RouteStatus.PLANNED)
    
    # Route Metrics
    total_distance = Column(Float)  # miles
    estimated_duration = Column(Integer)  # minutes
    total_deliveries = Column(Integer, default=0)
    
    # Difficulty and Fairness
    average_difficulty = Column(Float, default=1.0)
    workload_score = Column(Float)  # Combined difficulty * deliveries
    fairness_score = Column(Float)  # How fair this assignment is
    
    # Optimization Data
    optimization_algorithm = Column(String, default="fairness_aware")
    optimization_parameters = Column(JSON)
    alternative_assignments = Column(JSON)  # Other possible assignments considered
    
    # Financial
    total_base_pay = Column(Float)
    total_bonuses = Column(Float)
    total_pay = Column(Float)
    
    # Explanation and Audit
    assignment_explanation = Column(String)  # Human-readable explanation
    fairness_justification = Column(String)  # Why this assignment is fair
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    
    # Relationships
    driver = relationship("Driver", backref="routes")
    deliveries = relationship("Delivery", back_populates="route")

    def __repr__(self):
        return f"<Route(id={self.id}, driver_id={self.driver_id}, deliveries={self.total_deliveries})>"