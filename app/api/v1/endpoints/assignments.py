from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime

from app import crud, schemas
from app.models import user as user_model, driver as driver_model, assignment as assignment_model, delivery as delivery_model
from app.api import deps

router = APIRouter()

@router.get("/", response_model=List[schemas.Assignment])
def read_assignments(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: user_model.User = Depends(deps.get_current_admin_or_dispatcher),
) -> Any:
    """
    Retrieve assignments.
    """
    assignments = crud.assignment.get_multi(db, skip=skip, limit=limit)
    return assignments

@router.post("/", response_model=schemas.Assignment)
def create_assignment(
    *,
    db: Session = Depends(deps.get_db),
    assignment_in: schemas.AssignmentCreate,
    current_user: user_model.User = Depends(deps.get_current_admin_or_dispatcher),
) -> Any:
    """
    Create new assignment.
    """
    # Check if delivery exists and is not already assigned
    delivery = crud.delivery.get(db, id=assignment_in.delivery_id)
    if not delivery:
        raise HTTPException(status_code=404, detail="Delivery not found")
    
    existing_assignment = crud.assignment.get_by_delivery(db, delivery_id=assignment_in.delivery_id)
    if existing_assignment:
        raise HTTPException(status_code=400, detail="Delivery already assigned")
    
    # Check if driver exists and is available
    driver = crud.driver.get(db, id=assignment_in.driver_id)
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")
    
    assignment = crud.assignment.create(db, obj_in=assignment_in)
    
    # Update delivery status
    crud.delivery.update_status(db, delivery_id=assignment_in.delivery_id, status=delivery_model.DeliveryStatus.ASSIGNED)
    
    return assignment

@router.get("/driver/{driver_id}", response_model=List[schemas.Assignment])
def get_driver_assignments(
    *,
    db: Session = Depends(deps.get_db),
    driver_id: int,
    current_user: user_model.User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Get assignments for a specific driver.
    """
    # Check if user is requesting their own assignments or is admin/dispatcher
    if current_user.role == user_model.UserRole.DRIVER:
        driver = crud.driver.get_by_user_id(db, user_id=current_user.id)
        if not driver or driver.id != driver_id:
            raise HTTPException(status_code=403, detail="Can only view own assignments")
    elif current_user.role not in [user_model.UserRole.ADMIN, user_model.UserRole.DISPATCHER]:
        raise HTTPException(status_code=403, detail="Insufficient privileges")
    
    assignments = crud.assignment.get_by_driver(db, driver_id=driver_id)
    return assignments

@router.get("/driver/{driver_id}/active", response_model=List[schemas.Assignment])
def get_driver_active_assignments(
    *,
    db: Session = Depends(deps.get_db),
    driver_id: int,
    current_user: user_model.User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Get active assignments for a specific driver.
    """
    # Check if user is requesting their own assignments or is admin/dispatcher
    if current_user.role == user_model.UserRole.DRIVER:
        driver = crud.driver.get_by_user_id(db, user_id=current_user.id)
        if not driver or driver.id != driver_id:
            raise HTTPException(status_code=403, detail="Can only view own assignments")
    elif current_user.role not in [user_model.UserRole.ADMIN, user_model.UserRole.DISPATCHER]:
        raise HTTPException(status_code=403, detail="Insufficient privileges")
    
    assignments = crud.assignment.get_active_assignments(db, driver_id=driver_id)
    return assignments

@router.put("/{assignment_id}/accept")
def accept_assignment(
    *,
    db: Session = Depends(deps.get_db),
    assignment_id: int,
    current_driver: driver_model.Driver = Depends(deps.get_current_driver),
) -> Any:
    """
    Accept an assignment.
    """
    assignment = crud.assignment.get(db, id=assignment_id)
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    
    if assignment.driver_id != current_driver.id:
        raise HTTPException(status_code=403, detail="Can only accept own assignments")
    
    if assignment.status != assignment_model.AssignmentStatus.ASSIGNED:
        raise HTTPException(status_code=400, detail="Assignment cannot be accepted")
    
    assignment_update = schemas.AssignmentUpdate(
        status=assignment_model.AssignmentStatus.ACCEPTED,
        accepted_at=datetime.utcnow()
    )
    assignment = crud.assignment.update(db, db_obj=assignment, obj_in=assignment_update)
    
    return {"message": "Assignment accepted successfully"}

@router.put("/{assignment_id}/complete")
def complete_assignment(
    *,
    db: Session = Depends(deps.get_db),
    assignment_id: int,
    actual_duration: int,
    actual_distance: float,
    driver_rating: float = None,
    current_driver: driver_model.Driver = Depends(deps.get_current_driver),
) -> Any:
    """
    Complete an assignment.
    """
    assignment = crud.assignment.get(db, id=assignment_id)
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    
    if assignment.driver_id != current_driver.id:
        raise HTTPException(status_code=403, detail="Can only complete own assignments")
    
    if assignment.status not in [assignment_model.AssignmentStatus.ACCEPTED, assignment_model.AssignmentStatus.IN_PROGRESS]:
        raise HTTPException(status_code=400, detail="Assignment cannot be completed")
    
    assignment = crud.assignment.complete_assignment(
        db, 
        assignment_id=assignment_id,
        actual_duration=actual_duration,
        actual_distance=actual_distance,
        driver_rating=driver_rating
    )
    
    # Update delivery status
    crud.delivery.update_status(db, delivery_id=assignment.delivery_id, status=delivery_model.DeliveryStatus.DELIVERED)
    
    return {"message": "Assignment completed successfully"}