from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, Enum, Float
from sqlalchemy.sql import func
import enum
from app.db.base_class import Base

class AuditAction(str, enum.Enum):
    ASSIGNMENT_CREATED = "assignment_created"
    ASSIGNMENT_MODIFIED = "assignment_modified"
    ASSIGNMENT_CANCELLED = "assignment_cancelled"
    PAY_CALCULATED = "pay_calculated"
    FAIRNESS_EVALUATED = "fairness_evaluated"
    BIAS_DETECTED = "bias_detected"
    MANUAL_OVERRIDE = "manual_override"
    SYSTEM_DECISION = "system_decision"

class AuditSeverity(str, enum.Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"

class AuditLog(Base):
    id = Column(Integer, primary_key=True, index=True)
    
    # Action details
    action = Column(Enum(AuditAction), nullable=False)
    severity = Column(Enum(AuditSeverity), default=AuditSeverity.INFO)
    
    # Context
    user_id = Column(Integer, nullable=True)  # Who performed the action
    driver_id = Column(Integer, nullable=True)  # Affected driver
    delivery_id = Column(Integer, nullable=True)  # Affected delivery
    assignment_id = Column(Integer, nullable=True)  # Affected assignment
    
    # Details
    description = Column(Text, nullable=False)
    inputs = Column(JSON, nullable=True)  # Input data that led to decision
    outputs = Column(JSON, nullable=True)  # Decision outputs
    reasoning = Column(Text, nullable=True)  # Human-readable reasoning
    
    # Bias and fairness tracking
    bias_score = Column(Float, nullable=True)  # 0.0 to 1.0
    fairness_impact = Column(Text, nullable=True)
    
    # System metadata
    system_version = Column(String, nullable=True)
    model_version = Column(String, nullable=True)
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())