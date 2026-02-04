"""
Driver model for tracking driver information and performance
"""

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.database import Base

class Driver(Base):
    __tablename__ = "drivers"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    
    # Driver Information
    license_number = Column(String, unique=True, nullable=False)
    vehicle_type = Column(String, nullable=False)  # bike, car, truck
    vehicle_capacity = Column(Float, default=1.0)  # relative capacity
    
    # Performance Metrics
    total_deliveries = Column(Integer, default=0)
    total_distance = Column(Float, default=0.0)  # miles
    total_earnings = Column(Float, default=0.0)  # dollars
    average_rating = Column(Float, default=5.0)
    
    # Workload Tracking
    current_workload_score = Column(Float, default=0.0)
    weekly_workload_score = Column(Float, default=0.0)
    monthly_workload_score = Column(Float, default=0.0)
    
    # Availability
    is_available = Column(Boolean, default=True)
    current_location_lat = Column(Float)
    current_location_lng = Column(Float)
    
    # ML Features (JSON for flexibility)
    performance_features = Column(JSON, default=dict)
    fairness_adjustments = Column(JSON, default=dict)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", backref="driver_profile")
    deliveries = relationship("Delivery", back_populates="driver")

    def __repr__(self):
        return f"<Driver(id={self.id}, license='{self.license_number}', workload={self.current_workload_score})>"