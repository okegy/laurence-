"""
Driver management endpoints - Supabase version
"""

from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status

from app.core.security import get_current_user, require_dispatcher
from app.db.supabase_client import get_db_client
from app.schemas.driver import DriverCreate, DriverResponse, DriverUpdate
from app.services.fairness_engine import FairnessEngine

router = APIRouter()

@router.post("/", response_model=DriverResponse)
async def create_driver(
    driver_data: DriverCreate,
    current_user: str = Depends(require_dispatcher),
):
    """Create a new driver profile"""
    
    db = get_db_client()
    
    # Check if user exists
    user = db.get_user_by_id(driver_data.user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Check if driver profile already exists
    existing_driver = db.get_driver_by_user_id(driver_data.user_id)
    if existing_driver:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Driver profile already exists for this user"
        )
    
    # Create driver
    driver = db.create_driver(
        user_id=driver_data.user_id,
        name=driver_data.name or user.get('full_name', ''),
        phone=driver_data.phone or '',
        vehicle_type=driver_data.vehicle_type,
        license_plate=driver_data.license_plate
    )
    
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create driver"
        )
    
    # Update additional fields
    update_data = {
        "license_number": driver_data.license_number,
        "vehicle_capacity": driver_data.vehicle_capacity or 1.0,
        "current_location_lat": driver_data.current_location_lat,
        "current_location_lng": driver_data.current_location_lng,
        "current_latitude": driver_data.current_location_lat,
        "current_longitude": driver_data.current_location_lng,
        "is_available": True
    }
    
    updated_driver = db.update_driver(driver['id'], update_data)
    if updated_driver:
        driver = updated_driver
    
    return DriverResponse(
        id=driver['id'],
        user_id=driver['user_id'],
        license_number=driver.get('license_number'),
        vehicle_type=driver.get('vehicle_type'),
        vehicle_capacity=driver.get('vehicle_capacity', 1.0),
        current_location_lat=driver.get('current_location_lat') or driver.get('current_latitude'),
        current_location_lng=driver.get('current_location_lng') or driver.get('current_longitude'),
        is_available=driver.get('is_available', True),
        total_deliveries=driver.get('total_deliveries', 0),
        total_distance=driver.get('total_distance', 0.0),
        total_earnings=driver.get('total_earnings', 0.0),
        average_rating=driver.get('average_rating') or driver.get('rating', 5.0),
        current_workload_score=driver.get('current_workload_score', 0.0)
    )

@router.get("/", response_model=List[DriverResponse])
async def list_drivers(
    available_only: bool = False,
    limit: int = 50,
    offset: int = 0,
    current_user: str = Depends(get_current_user),
):
    """List all drivers"""
    
    db = get_db_client()
    
    drivers = db.get_all_drivers(available_only=available_only, limit=limit, offset=offset)
    
    return [
        DriverResponse(
            id=d['id'],
            user_id=d['user_id'],
            license_number=d.get('license_number', ''),
            vehicle_type=d.get('vehicle_type', 'car'),
            vehicle_capacity=d.get('vehicle_capacity', 1.0),
            current_location_lat=d.get('current_location_lat') or d.get('current_latitude'),
            current_location_lng=d.get('current_location_lng') or d.get('current_longitude'),
            is_available=d.get('is_available', True),
            total_deliveries=d.get('total_deliveries', 0),
            total_distance=d.get('total_distance', 0.0),
            total_earnings=d.get('total_earnings', 0.0),
            average_rating=d.get('average_rating') or d.get('rating', 5.0),
            current_workload_score=d.get('current_workload_score', 0.0),
            weekly_workload_score=d.get('weekly_workload_score', 0.0),
            monthly_workload_score=d.get('monthly_workload_score', 0.0),
            performance_features=d.get('performance_features', {}),
            fairness_adjustments=d.get('fairness_adjustments', {}),
            created_at=d.get('created_at', datetime.utcnow()),
            updated_at=d.get('updated_at')
        )
        for d in drivers
    ]

@router.get("/{driver_id}", response_model=DriverResponse)
async def get_driver(
    driver_id: int,
    current_user: str = Depends(get_current_user),
):
    """Get driver by ID"""
    
    db = get_db_client()
    
    driver = db.get_driver_by_id(driver_id)
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Driver not found"
        )
    
    return DriverResponse(
        id=driver['id'],
        user_id=driver['user_id'],
        license_number=driver.get('license_number'),
        vehicle_type=driver.get('vehicle_type'),
        vehicle_capacity=driver.get('vehicle_capacity', 1.0),
        current_location_lat=driver.get('current_location_lat') or driver.get('current_latitude'),
        current_location_lng=driver.get('current_location_lng') or driver.get('current_longitude'),
        is_available=driver.get('is_available', True),
        total_deliveries=driver.get('total_deliveries', 0),
        total_distance=driver.get('total_distance', 0.0),
        total_earnings=driver.get('total_earnings', 0.0),
        average_rating=driver.get('average_rating') or driver.get('rating', 5.0),
        current_workload_score=driver.get('current_workload_score', 0.0)
    )

@router.put("/{driver_id}", response_model=DriverResponse)
async def update_driver(
    driver_id: int,
    driver_update: DriverUpdate,
    current_user: str = Depends(get_current_user),
):
    """Update driver information"""
    
    db = get_db_client()
    
    driver = db.get_driver_by_id(driver_id)
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Driver not found"
        )
    
    # Update fields
    update_data = driver_update.dict(exclude_unset=True)
    
    # Handle location fields
    if 'current_location_lat' in update_data:
        update_data['current_latitude'] = update_data['current_location_lat']
    if 'current_location_lng' in update_data:
        update_data['current_longitude'] = update_data['current_location_lng']
    
    updated_driver = db.update_driver(driver_id, update_data)
    
    if not updated_driver:
        updated_driver = db.get_driver_by_id(driver_id)
    
    return DriverResponse(
        id=updated_driver['id'],
        user_id=updated_driver['user_id'],
        license_number=updated_driver.get('license_number', ''),
        vehicle_type=updated_driver.get('vehicle_type', 'car'),
        vehicle_capacity=updated_driver.get('vehicle_capacity', 1.0),
        current_location_lat=updated_driver.get('current_location_lat') or updated_driver.get('current_latitude'),
        current_location_lng=updated_driver.get('current_location_lng') or updated_driver.get('current_longitude'),
        is_available=updated_driver.get('is_available', True),
        total_deliveries=updated_driver.get('total_deliveries', 0),
        total_distance=updated_driver.get('total_distance', 0.0),
        total_earnings=updated_driver.get('total_earnings', 0.0),
        average_rating=updated_driver.get('average_rating') or updated_driver.get('rating', 5.0),
        current_workload_score=updated_driver.get('current_workload_score', 0.0),
        weekly_workload_score=updated_driver.get('weekly_workload_score', 0.0),
        monthly_workload_score=updated_driver.get('monthly_workload_score', 0.0),
        performance_features=updated_driver.get('performance_features', {}),
        fairness_adjustments=updated_driver.get('fairness_adjustments', {}),
        created_at=updated_driver.get('created_at', datetime.utcnow()),
        updated_at=updated_driver.get('updated_at')
    )

@router.get("/{driver_id}/fairness-metrics")
async def get_driver_fairness_metrics(
    driver_id: int,
    current_user: str = Depends(get_current_user),
):
    """Get detailed fairness metrics for a driver"""
    
    db = get_db_client()
    
    driver = db.get_driver_by_id(driver_id)
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Driver not found"
        )
    
    fairness_engine = FairnessEngine(db)
    metrics = fairness_engine.get_driver_fairness_metrics(driver)
    
    return {
        "driver_id": driver_id,
        "workload_score": metrics.workload_score,
        "difficulty_average": metrics.difficulty_average,
        "pay_per_hour": metrics.pay_per_hour,
        "recent_assignments": metrics.recent_assignments,
        "fairness_adjustment": metrics.fairness_adjustment,
        "explanation": metrics.explanation,
        "performance_summary": {
            "total_deliveries": driver.get('total_deliveries', 0),
            "total_distance": driver.get('total_distance', 0.0),
            "total_earnings": driver.get('total_earnings', 0.0),
            "average_rating": driver.get('average_rating') or driver.get('rating', 5.0)
        }
    }

@router.post("/{driver_id}/location")
async def update_driver_location(
    driver_id: int,
    location_data: dict,
    current_user: str = Depends(get_current_user),
):
    """Update driver's current location"""
    
    db = get_db_client()
    
    driver = db.get_driver_by_id(driver_id)
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Driver not found"
        )
    
    # Verify user can update this driver's location
    if str(driver['user_id']) != current_user:
        # Check if user is dispatcher/admin
        user = db.get_user_by_id(int(current_user))
        if not user or user.get('role') not in ["admin", "dispatcher"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to update this driver's location"
            )
    
    lat = location_data.get("lat") or location_data.get("latitude")
    lng = location_data.get("lng") or location_data.get("longitude")
    
    db.update_driver(driver_id, {
        "current_location_lat": lat,
        "current_location_lng": lng,
        "current_latitude": lat,
        "current_longitude": lng
    })
    
    return {"message": "Location updated successfully"}

@router.post("/{driver_id}/availability")
async def toggle_driver_availability(
    driver_id: int,
    availability_data: dict,
    current_user: str = Depends(get_current_user),
):
    """Toggle driver availability"""
    
    db = get_db_client()
    
    driver = db.get_driver_by_id(driver_id)
    if not driver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Driver not found"
        )
    
    # Verify user can update this driver's availability
    if str(driver['user_id']) != current_user:
        user = db.get_user_by_id(int(current_user))
        if not user or user.get('role') not in ["admin", "dispatcher"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to update this driver's availability"
            )
    
    new_availability = availability_data.get("available", not driver.get('is_available', False))
    
    db.update_driver(driver_id, {
        "is_available": new_availability
    })
    
    return {
        "message": "Availability updated successfully",
        "available": new_availability
    }
