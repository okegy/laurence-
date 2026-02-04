from typing import List, Optional
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.crud.base import CRUDBase
from app.models.audit_log import AuditLog, AuditAction, AuditSeverity
from app.schemas.audit_log import AuditLogCreate

class CRUDAuditLog(CRUDBase[AuditLog, AuditLogCreate, AuditLogCreate]):
    def get_by_action(self, db: Session, *, action: AuditAction) -> List[AuditLog]:
        return db.query(AuditLog).filter(AuditLog.action == action).all()

    def get_by_severity(self, db: Session, *, severity: AuditSeverity) -> List[AuditLog]:
        return db.query(AuditLog).filter(AuditLog.severity == severity).all()

    def get_recent_logs(self, db: Session, *, hours: int = 24) -> List[AuditLog]:
        cutoff_time = datetime.utcnow() - timedelta(hours=hours)
        return db.query(AuditLog).filter(
            AuditLog.created_at >= cutoff_time
        ).order_by(AuditLog.created_at.desc()).all()

    def get_bias_alerts(self, db: Session, *, threshold: float = 0.7) -> List[AuditLog]:
        return db.query(AuditLog).filter(
            AuditLog.bias_score >= threshold
        ).order_by(AuditLog.created_at.desc()).all()

    def get_by_driver(self, db: Session, *, driver_id: int) -> List[AuditLog]:
        return db.query(AuditLog).filter(AuditLog.driver_id == driver_id).all()

audit_log = CRUDAuditLog(AuditLog)