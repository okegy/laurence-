from typing import TYPE_CHECKING
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Enum, JSON, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.db.base_class import Base

if TYPE_CHECKING:
    from .assignment import Assignment  # noqa: F401

class DeliveryStatus(str, enum.Enum):
    PENDING = "pending"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class DeliveryPriority(str, enum.Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"

class Delivery(Base):
    id = Column(Integer, primary_key=True, index=True)
    
    # Basic delivery info
    pickup_address = Column(String, nullable=False)
    pickup_latitude = Column(Float, nullable=False)
    pickup_longitude = Column(Float, nullable=False)
    delivery_address = Column(String, nullable=False)
    delivery_latitude = Column(Float, nullable=False)
    delivery_longitude = Column(Float, nullable=False)
    
    # Package details
    package_weight = Column(Float, nullable=False)  # in kg
    package_dimensions = Column(JSON, nullable=True)  # {"length": x, "width": y, "height": z}
    package_value = Column(Float, nullable=True)  # in currency units
    special_instructions = Column(Text, nullable=True)
    
    # Delivery constraints
    estimated_distance = Column(Float, nullable=False)  # in km
    estimated_duration = Column(Integer, nullable=False)  # in minutes
    delivery_window_start = Column(DateTime(timezone=True), nullable=True)
    delivery_window_end = Column(DateTime(timezone=True), nullable=True)
    priority = Column(Enum(DeliveryPriority), default=DeliveryPriority.NORMAL)
    
    # Building/location details
    pickup_floor = Column(Integer, default=0)
    delivery_floor = Column(Integer, default=0)
    has_elevator_pickup = Column(Boolean, default=True)
    has_elevator_delivery = Column(Boolean, default=True)
    
    # Status and timing
    status = Column(Enum(DeliveryStatus), default=DeliveryStatus.PENDING)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Customer info
    customer_name = Column(String, nullable=False)
    customer_phone = Column(String, nullable=False)
    
    # Relationships
    assignment = relationship("Assignment", back_populates="delivery", uselist=False)