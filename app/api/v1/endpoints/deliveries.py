from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import crud, schemas
from app.models import user as user_model
from app.api import deps

router = APIRouter()

@router.get("/", response_model=List[schemas.Delivery])
def read_deliveries(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: user_model.User = Depends(deps.get_current_admin_or_dispatcher),
) -> Any:
    """
    Retrieve deliveries.
    """
    deliveries = crud.delivery.get_multi(db, skip=skip, limit=limit)
    return deliveries

@router.post("/", response_model=schemas.Delivery)
def create_delivery(
    *,
    db: Session = Depends(deps.get_db),
    delivery_in: schemas.DeliveryCreate,
    current_user: user_model.User = Depends(deps.get_current_admin_or_dispatcher),
) -> Any:
    """
    Create new delivery.
    """
    delivery = crud.delivery.create(db, obj_in=delivery_in)
    return delivery

@router.get("/pending", response_model=List[schemas.Delivery])
def get_pending_deliveries(
    db: Session = Depends(deps.get_db),
    current_user: user_model.User = Depends(deps.get_current_admin_or_dispatcher),
) -> Any:
    """
    Get all pending deliveries.
    """
    deliveries = crud.delivery.get_pending_deliveries(db)
    return deliveries

@router.get("/{delivery_id}", response_model=schemas.Delivery)
def read_delivery(
    *,
    db: Session = Depends(deps.get_db),
    delivery_id: int,
    current_user: user_model.User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Get delivery by ID.
    """
    delivery = crud.delivery.get(db, id=delivery_id)
    if not delivery:
        raise HTTPException(status_code=404, detail="Delivery not found")
    return delivery

@router.put("/{delivery_id}", response_model=schemas.Delivery)
def update_delivery(
    *,
    db: Session = Depends(deps.get_db),
    delivery_id: int,
    delivery_in: schemas.DeliveryUpdate,
    current_user: user_model.User = Depends(deps.get_current_admin_or_dispatcher),
) -> Any:
    """
    Update a delivery.
    """
    delivery = crud.delivery.get(db, id=delivery_id)
    if not delivery:
        raise HTTPException(status_code=404, detail="Delivery not found")
    delivery = crud.delivery.update(db, db_obj=delivery, obj_in=delivery_in)
    return delivery