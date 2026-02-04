"""
Delivery model for tracking individual delivery requests
"""

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, JSON, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from app.db.database import Base

class DeliveryStatus(str, enum.Enum):
    PENDING = "pending"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class DeliveryPriority(str, enum.Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"

class Delivery(Base):
    __tablename__ = "deliveries"

    id = Column(Integer, primary_key=True, index=True)
    
    # Assignment
    driver_id = Column(Integer, ForeignKey("drivers.id"), nullable=True)
    route_id = Column(Integer, ForeignKey("routes.id"), nullable=True)
    
    # Delivery Details
    pickup_address = Column(String, nullable=False)
    pickup_lat = Column(Float, nullable=False)
    pickup_lng = Column(Float, nullable=False)
    
    delivery_address = Column(String, nullable=False)
    delivery_lat = Column(Float, nullable=False)
    delivery_lng = Column(Float, nullable=False)
    
    # Metadata
    customer_name = Column(String)
    customer_phone = Column(String)
    package_weight = Column(Float, default=1.0)  # pounds
    package_value = Column(Float, default=0.0)  # dollars
    special_instructions = Column(String)
    
    # Scheduling
    requested_pickup_time = Column(DateTime(timezone=True))
    requested_delivery_time = Column(DateTime(timezone=True))
    estimated_duration = Column(Integer)  # minutes
    
    # Status and Priority
    status = Column(Enum(DeliveryStatus), default=DeliveryStatus.PENDING)
    priority = Column(Enum(DeliveryPriority), default=DeliveryPriority.NORMAL)
    
    # Difficulty and Fairness Metrics
    base_distance = Column(Float)  # miles
    estimated_difficulty = Column(Float, default=1.0)  # 1.0 = average
    traffic_factor = Column(Float, default=1.0)
    weather_factor = Column(Float, default=1.0)
    final_difficulty_score = Column(Float)
    
    # Payment
    base_pay = Column(Float)
    difficulty_bonus = Column(Float, default=0.0)
    fairness_adjustment = Column(Float, default=0.0)
    total_pay = Column(Float)
    
    # ML Predictions and Explanations
    ml_effort_prediction = Column(Float)
    ml_confidence = Column(Float)
    shap_explanation = Column(JSON)  # SHAP values for explainability
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    assigned_at = Column(DateTime(timezone=True))
    picked_up_at = Column(DateTime(timezone=True))
    delivered_at = Column(DateTime(timezone=True))
    
    # Relationships
    driver = relationship("Driver", back_populates="deliveries", lazy="select")
    route = relationship("Route", back_populates="deliveries", lazy="select")

    def __repr__(self):
        return f"<Delivery(id={self.id}, status='{self.status}', difficulty={self.final_difficulty_score})>"