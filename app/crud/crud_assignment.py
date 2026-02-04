from typing import List, Optional
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.crud.base import CRUDBase
from app.models.assignment import Assignment, AssignmentStatus
from app.schemas.assignment import AssignmentCreate, AssignmentUpdate

class CRUDAssignment(CRUDBase[Assignment, AssignmentCreate, AssignmentUpdate]):
    def get_by_driver(self, db: Session, *, driver_id: int) -> List[Assignment]:
        return db.query(Assignment).filter(Assignment.driver_id == driver_id).all()

    def get_by_delivery(self, db: Session, *, delivery_id: int) -> Optional[Assignment]:
        return db.query(Assignment).filter(Assignment.delivery_id == delivery_id).first()

    def get_recent_assignments(
        self, db: Session, *, driver_id: int, days: int = 7
    ) -> List[Assignment]:
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        return db.query(Assignment).filter(
            Assignment.driver_id == driver_id,
            Assignment.assigned_at >= cutoff_date
        ).all()

    def get_active_assignments(self, db: Session, *, driver_id: int) -> List[Assignment]:
        return db.query(Assignment).filter(
            Assignment.driver_id == driver_id,
            Assignment.status.in_([
                AssignmentStatus.ASSIGNED,
                AssignmentStatus.ACCEPTED,
                AssignmentStatus.IN_PROGRESS
            ])
        ).all()

    def complete_assignment(
        self, 
        db: Session, 
        *, 
        assignment_id: int,
        actual_duration: int,
        actual_distance: float,
        driver_rating: Optional[float] = None
    ) -> Optional[Assignment]:
        assignment = self.get(db, id=assignment_id)
        if assignment:
            assignment.status = AssignmentStatus.COMPLETED
            assignment.completed_at = datetime.utcnow()
            assignment.actual_duration = actual_duration
            assignment.actual_distance = actual_distance
            if driver_rating:
                assignment.driver_rating = driver_rating
            db.add(assignment)
            db.commit()
            db.refresh(assignment)
        return assignment

assignment = CRUDAssignment(Assignment)