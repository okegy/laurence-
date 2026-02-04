"""
Audit log model for tracking all system decisions and changes
"""

from sqlalchemy import Column, Integer, String, DateTime, JSON, Enum, ForeignKey
from sqlalchemy.sql import func
import enum

from app.db.database import Base

class AuditAction(str, enum.Enum):
    DELIVERY_CREATED = "delivery_created"
    DELIVERY_ASSIGNED = "delivery_assigned"
    ROUTE_OPTIMIZED = "route_optimized"
    PAY_CALCULATED = "pay_calculated"
    FAIRNESS_ADJUSTMENT = "fairness_adjustment"
    ML_PREDICTION = "ml_prediction"
    USER_ACTION = "user_action"
    SYSTEM_ERROR = "system_error"

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    
    # Action Details
    action = Column(Enum(AuditAction), nullable=False)
    entity_type = Column(String)  # delivery, route, driver, etc.
    entity_id = Column(Integer)
    
    # User Context
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    user_role = Column(String)
    
    # Decision Context
    decision_data = Column(JSON)  # Input data used for decision
    result_data = Column(JSON)   # Output/result of the decision
    explanation = Column(String)  # Human-readable explanation
    
    # Fairness and ML Context
    fairness_metrics = Column(JSON)  # Fairness calculations
    ml_features = Column(JSON)       # ML model inputs
    ml_predictions = Column(JSON)    # ML model outputs
    shap_values = Column(JSON)       # SHAP explanations
    
    # System Context
    algorithm_version = Column(String)
    model_version = Column(String)
    system_parameters = Column(JSON)
    
    # Metadata
    ip_address = Column(String)
    user_agent = Column(String)
    session_id = Column(String)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self):
        return f"<AuditLog(id={self.id}, action='{self.action}', entity={self.entity_type}:{self.entity_id})>"