from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import crud, schemas
from app.models import user as user_model, driver as driver_model
from app.api import deps

router = APIRouter()

@router.get("/", response_model=List[schemas.Driver])
def read_drivers(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: user_model.User = Depends(deps.get_current_admin_or_dispatcher),
) -> Any:
    """
    Retrieve drivers.
    """
    drivers = crud.driver.get_multi(db, skip=skip, limit=limit)
    return drivers

@router.post("/", response_model=schemas.Driver)
def create_driver(
    *,
    db: Session = Depends(deps.get_db),
    driver_in: schemas.DriverCreate,
    current_user: user_model.User = Depends(deps.get_current_active_superuser),
) -> Any:
    """
    Create new driver.
    """
    # Check if user exists and is a driver
    user = crud.user.get(db, id=driver_in.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.role != models.user.UserRole.DRIVER:
        raise HTTPException(status_code=400, detail="User is not a driver")
    
    # Check if driver profile already exists
    existing_driver = crud.driver.get_by_user_id(db, user_id=driver_in.user_id)
    if existing_driver:
        raise HTTPException(status_code=400, detail="Driver profile already exists")
    
    driver = crud.driver.create(db, obj_in=driver_in)
    return driver

@router.get("/me", response_model=schemas.Driver)
def read_driver_me(
    db: Session = Depends(deps.get_db),
    current_driver: driver_model.Driver = Depends(deps.get_current_driver),
) -> Any:
    """
    Get current driver profile.
    """
    return current_driver

@router.put("/me", response_model=schemas.Driver)
def update_driver_me(
    *,
    db: Session = Depends(deps.get_db),
    driver_in: schemas.DriverUpdate,
    current_driver: driver_model.Driver = Depends(deps.get_current_driver),
) -> Any:
    """
    Update own driver profile.
    """
    driver = crud.driver.update(db, db_obj=current_driver, obj_in=driver_in)
    return driver

@router.get("/available", response_model=List[schemas.Driver])
def get_available_drivers(
    db: Session = Depends(deps.get_db),
    current_user: user_model.User = Depends(deps.get_current_admin_or_dispatcher),
) -> Any:
    """
    Get all available drivers.
    """
    drivers = crud.driver.get_available_drivers(db)
    return drivers

@router.put("/{driver_id}/location")
def update_driver_location(
    *,
    db: Session = Depends(deps.get_db),
    driver_id: int,
    latitude: float,
    longitude: float,
    current_user: user_model.User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Update driver location.
    """
    # Check if user is updating their own location or is admin/dispatcher
    if current_user.role == user_model.UserRole.DRIVER:
        driver = crud.driver.get_by_user_id(db, user_id=current_user.id)
        if not driver or driver.id != driver_id:
            raise HTTPException(status_code=403, detail="Can only update own location")
    elif current_user.role not in [user_model.UserRole.ADMIN, user_model.UserRole.DISPATCHER]:
        raise HTTPException(status_code=403, detail="Insufficient privileges")
    
    driver = crud.driver.update_location(db, driver_id=driver_id, latitude=latitude, longitude=longitude)
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")
    
    return {"message": "Location updated successfully"}

@router.put("/{driver_id}/status")
def update_driver_status(
    *,
    db: Session = Depends(deps.get_db),
    driver_id: int,
    status: driver_model.DriverStatus,
    current_user: user_model.User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Update driver status.
    """
    # Check if user is updating their own status or is admin/dispatcher
    if current_user.role == user_model.UserRole.DRIVER:
        driver = crud.driver.get_by_user_id(db, user_id=current_user.id)
        if not driver or driver.id != driver_id:
            raise HTTPException(status_code=403, detail="Can only update own status")
    elif current_user.role not in [user_model.UserRole.ADMIN, user_model.UserRole.DISPATCHER]:
        raise HTTPException(status_code=403, detail="Insufficient privileges")
    
    driver = crud.driver.update_status(db, driver_id=driver_id, status=status)
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")
    
    return {"message": "Status updated successfully"}