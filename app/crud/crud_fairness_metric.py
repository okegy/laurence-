from typing import Optional
from sqlalchemy.orm import Session
from datetime import datetime
from app.crud.base import CRUDBase
from app.models.fairness_metric import FairnessMetric
from app.schemas.fairness_metric import FairnessMetricCreate

class CRUDFairnessMetric(CRUDBase[FairnessMetric, FairnessMetricCreate, FairnessMetricCreate]):
    def get_latest_by_driver(self, db: Session, *, driver_id: int) -> Optional[FairnessMetric]:
        return db.query(FairnessMetric).filter(
            FairnessMetric.driver_id == driver_id
        ).order_by(FairnessMetric.calculated_at.desc()).first()

    def get_by_driver_and_period(
        self, 
        db: Session, 
        *, 
        driver_id: int, 
        period_start: datetime, 
        period_end: datetime
    ) -> Optional[FairnessMetric]:
        return db.query(FairnessMetric).filter(
            FairnessMetric.driver_id == driver_id,
            FairnessMetric.period_start == period_start,
            FairnessMetric.period_end == period_end
        ).first()

fairness_metric = CRUDFairnessMetric(FairnessMetric)