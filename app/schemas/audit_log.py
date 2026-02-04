from typing import Optional, Dict, Any
from pydantic import BaseModel
from datetime import datetime
from app.models.audit_log import AuditAction, AuditSeverity

class AuditLogBase(BaseModel):
    action: AuditAction
    severity: Optional[AuditSeverity] = AuditSeverity.INFO
    user_id: Optional[int] = None
    driver_id: Optional[int] = None
    delivery_id: Optional[int] = None
    assignment_id: Optional[int] = None
    description: str
    inputs: Optional[Dict[str, Any]] = None
    outputs: Optional[Dict[str, Any]] = None
    reasoning: Optional[str] = None
    bias_score: Optional[float] = None
    fairness_impact: Optional[str] = None
    system_version: Optional[str] = None
    model_version: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None

class AuditLogCreate(AuditLogBase):
    pass

class AuditLogInDBBase(AuditLogBase):
    id: Optional[int] = None
    created_at: Optional[datetime] = None

    class Config:
        orm_mode = True

class AuditLog(AuditLogInDBBase):
    pass