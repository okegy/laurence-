from typing import TYPE_CHECKING
from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.db.base_class import Base

if TYPE_CHECKING:
    from .user import User  # noqa: F401
    from .assignment import Assignment  # noqa: F401
    from .fairness_metric import FairnessMetric  # noqa: F401

class VehicleType(str, enum.Enum):
    BIKE = "bike"
    SCOOTER = "scooter"
    CAR = "car"
    VAN = "van"

class DriverStatus(str, enum.Enum):
    AVAILABLE = "available"
    BUSY = "busy"
    OFFLINE = "offline"
    ON_BREAK = "on_break"

class Driver(Base):
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id"), unique=True)
    name = Column(String, nullable=False)
    phone = Column(String, unique=True, nullable=False)
    vehicle_type = Column(Enum(VehicleType), nullable=False)
    license_plate = Column(String, nullable=True)
    current_latitude = Column(Float, nullable=True)
    current_longitude = Column(Float, nullable=True)
    status = Column(Enum(DriverStatus), default=DriverStatus.OFFLINE)
    is_verified = Column(Boolean, default=False)
    rating = Column(Float, default=5.0)
    total_deliveries = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="driver")
    assignments = relationship("Assignment", back_populates="driver")
    fairness_metrics = relationship("FairnessMetric", back_populates="driver")