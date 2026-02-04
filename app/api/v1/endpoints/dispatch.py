from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime

from app import crud
from app.models import user as user_model, delivery as delivery_model
from app.api import deps
from app.services.dispatch_engine import (
    DispatchEngine,
    DispatchContext,
    DispatchConstraints,
    DispatchResult,
    AssignmentPriority,
    dispatch_deliveries,
    create_optimized_assignments
)
from app.services.difficulty_engine import TrafficLevel, WeatherCondition

router = APIRouter()


class DispatchRequest(BaseModel):
    """Request for dispatch optimization"""
    delivery_ids: List[int]
    context: Optional[DispatchContext] = None
    constraints: Optional[DispatchConstraints] = None
    create_assignments: bool = False  # Whether to create actual assignments


class BatchDispatchRequest(BaseModel):
    """Request for batch dispatch of pending deliveries"""
    max_deliveries: Optional[int] = 50
    priority_filter: Optional[str] = None  # "urgent", "high", "normal", "low"
    context: Optional[DispatchContext] = None
    constraints: Optional[DispatchConstraints] = None
    create_assignments: bool = False


@router.post("/assign", response_model=DispatchResult)
def dispatch_assign(
    *,
    db: Session = Depends(deps.get_db),
    request: DispatchRequest,
    current_user: user_model.User = Depends(deps.get_current_admin_or_dispatcher),
) -> Any:
    """
    Optimize assignment of specific deliveries to available drivers.
    """
    # Validate deliveries exist and are pending
    valid_delivery_ids = []
    for delivery_id in request.delivery_ids:
        delivery = crud.delivery.get(db, id=delivery_id)
        if not delivery:
            raise HTTPException(status_code=404, detail=f"Delivery {delivery_id} not found")
        if delivery.status != delivery_model.DeliveryStatus.PENDING:
            raise HTTPException(status_code=400, detail=f"Delivery {delivery_id} is not pending")
        valid_delivery_ids.append(delivery_id)
    
    if not valid_delivery_ids:
        raise HTTPException(status_code=400, detail="No valid deliveries to assign")
    
    # Set default context if not provided
    context = request.context or DispatchContext()
    
    # Perform optimization
    if request.create_assignments:
        assignments, dispatch_result = create_optimized_assignments(
            db, valid_delivery_ids, context, request.constraints
        )
        
        # Add assignment IDs to result
        dispatch_result.optimization_summary["created_assignment_ids"] = [a.id for a in assignments]
        
        return dispatch_result
    else:
        return dispatch_deliveries(db, valid_delivery_ids, context, request.constraints)


@router.post("/batch", response_model=DispatchResult)
def dispatch_batch(
    *,
    db: Session = Depends(deps.get_db),
    request: BatchDispatchRequest,
    current_user: user_model.User = Depends(deps.get_current_admin_or_dispatcher),
) -> Any:
    """
    Batch dispatch of pending deliveries with optional filtering.
    """
    # Get pending deliveries
    pending_deliveries = crud.delivery.get_pending_deliveries(db)
    
    if not pending_deliveries:
        return DispatchResult(
            assignments=[],
            unassigned_deliveries=[],
            optimization_summary={"message": "No pending deliveries"},
            total_cost=0.0,
            average_fairness=0.0
        )
    
    # Apply priority filter if specified
    if request.priority_filter:
        pending_deliveries = [
            d for d in pending_deliveries 
            if d.priority.value == request.priority_filter
        ]
    
    # Limit number of deliveries
    if request.max_deliveries:
        pending_deliveries = pending_deliveries[:request.max_deliveries]
    
    delivery_ids = [d.id for d in pending_deliveries]
    
    if not delivery_ids:
        return DispatchResult(
            assignments=[],
            unassigned_deliveries=[],
            optimization_summary={"message": "No deliveries match criteria"},
            total_cost=0.0,
            average_fairness=0.0
        )
    
    # Set default context if not provided
    context = request.context or DispatchContext()
    
    # Perform optimization
    if request.create_assignments:
        assignments, dispatch_result = create_optimized_assignments(
            db, delivery_ids, context, request.constraints
        )
        
        # Add assignment IDs to result
        dispatch_result.optimization_summary["created_assignment_ids"] = [a.id for a in assignments]
        
        return dispatch_result
    else:
        return dispatch_deliveries(db, delivery_ids, context, request.constraints)


@router.get("/preview/{delivery_id}")
def preview_assignment(
    *,
    db: Session = Depends(deps.get_db),
    delivery_id: int,
    traffic_level: Optional[TrafficLevel] = TrafficLevel.MODERATE,
    weather_condition: Optional[WeatherCondition] = WeatherCondition.CLEAR,
    is_rush_hour: Optional[bool] = False,
    current_user: user_model.User = Depends(deps.get_current_admin_or_dispatcher),
) -> Any:
    """
    Preview potential assignments for a single delivery.
    """
    delivery = crud.delivery.get(db, id=delivery_id)
    if not delivery:
        raise HTTPException(status_code=404, detail="Delivery not found")
    
    if delivery.status != delivery_model.DeliveryStatus.PENDING:
        raise HTTPException(status_code=400, detail="Delivery is not pending")
    
    context = DispatchContext(
        traffic_level=traffic_level,
        weather_condition=weather_condition,
        is_rush_hour=is_rush_hour
    )
    
    result = dispatch_deliveries(db, [delivery_id], context)
    
    return {
        "delivery_id": delivery_id,
        "available_assignments": result.assignments,
        "context": context.dict(),
        "summary": result.optimization_summary
    }


@router.get("/available-drivers")
def get_available_drivers(
    *,
    db: Session = Depends(deps.get_db),
    current_user: user_model.User = Depends(deps.get_current_admin_or_dispatcher),
) -> Any:
    """
    Get list of drivers available for assignment.
    """
    drivers = crud.driver.get_available_drivers(db)
    
    driver_info = []
    for driver in drivers:
        # Get recent fairness info
        try:
            from app.services.fairness_engine import evaluate_driver_fairness
            fairness_result = evaluate_driver_fairness(db, driver.id)
            
            driver_info.append({
                "id": driver.id,
                "name": driver.name,
                "vehicle_type": driver.vehicle_type.value,
                "current_location": {
                    "latitude": driver.current_latitude,
                    "longitude": driver.current_longitude
                } if driver.current_latitude and driver.current_longitude else None,
                "fairness_index": fairness_result.fairness_index,
                "recommendation": fairness_result.recommendation,
                "workload_level": fairness_result.workload_level,
                "total_assignments_7d": fairness_result.factors.total_assignments,
                "extreme_route_count": fairness_result.factors.extreme_route_count
            })
        except Exception as e:
            # Fallback if fairness calculation fails
            driver_info.append({
                "id": driver.id,
                "name": driver.name,
                "vehicle_type": driver.vehicle_type.value,
                "current_location": {
                    "latitude": driver.current_latitude,
                    "longitude": driver.current_longitude
                } if driver.current_latitude and driver.current_longitude else None,
                "fairness_index": None,
                "recommendation": "unknown",
                "error": str(e)
            })
    
    return {
        "available_drivers": driver_info,
        "total_count": len(driver_info)
    }


@router.get("/pending-deliveries")
def get_pending_deliveries(
    *,
    db: Session = Depends(deps.get_db),
    priority_filter: Optional[str] = None,
    limit: Optional[int] = 50,
    current_user: user_model.User = Depends(deps.get_current_admin_or_dispatcher),
) -> Any:
    """
    Get list of pending deliveries ready for assignment.
    """
    pending_deliveries = crud.delivery.get_pending_deliveries(db)
    
    # Apply priority filter
    if priority_filter:
        pending_deliveries = [
            d for d in pending_deliveries 
            if d.priority.value == priority_filter
        ]
    
    # Apply limit
    if limit:
        pending_deliveries = pending_deliveries[:limit]
    
    delivery_info = []
    for delivery in pending_deliveries:
        delivery_info.append({
            "id": delivery.id,
            "pickup_address": delivery.pickup_address,
            "delivery_address": delivery.delivery_address,
            "package_weight": delivery.package_weight,
            "estimated_distance": delivery.estimated_distance,
            "estimated_duration": delivery.estimated_duration,
            "priority": delivery.priority.value,
            "delivery_window_end": delivery.delivery_window_end,
            "customer_name": delivery.customer_name,
            "created_at": delivery.created_at
        })
    
    return {
        "pending_deliveries": delivery_info,
        "total_count": len(delivery_info),
        "priority_filter": priority_filter
    }


@router.get("/optimization-settings")
def get_optimization_settings(
    current_user: user_model.User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Get current optimization settings and constraints.
    """
    return {
        "cost_weights": {
            "distance": "Travel distance and time (30%)",
            "fairness": "Fairness penalty based on workload (25%)",
            "fatigue": "Driver fatigue penalty (20%)",
            "difficulty": "Delivery difficulty factor (15%)",
            "urgency": "Delivery urgency factor (10%)"
        },
        "default_constraints": {
            "max_distance_km": 50.0,
            "max_working_hours": 12,
            "min_rest_time_hours": 8,
            "vehicle_compatibility": {
                "bike": ["small", "medium"],
                "scooter": ["small", "medium", "large"],
                "car": ["small", "medium", "large", "xl"],
                "van": ["small", "medium", "large", "xl", "oversized"]
            }
        },
        "context_options": {
            "traffic_levels": ["low", "moderate", "high", "severe"],
            "weather_conditions": ["clear", "light_rain", "heavy_rain", "snow", "storm"],
            "priority_overrides": ["urgent", "high", "normal", "low"]
        },
        "pay_rates": {
            "per_km": 2.50,
            "base_delivery": 8.00,
            "difficulty_multipliers": {
                "L1": 1.0,
                "L2": 1.2,
                "L3": 1.5,
                "L4": 2.0
            }
        }
    }


@router.post("/simulate")
def simulate_dispatch(
    *,
    db: Session = Depends(deps.get_db),
    request: DispatchRequest,
    current_user: user_model.User = Depends(deps.get_current_admin_or_dispatcher),
) -> Any:
    """
    Simulate dispatch optimization without creating assignments.
    Useful for testing different scenarios and contexts.
    """
    # Force simulation mode
    request.create_assignments = False
    
    # Validate deliveries exist
    for delivery_id in request.delivery_ids:
        delivery = crud.delivery.get(db, id=delivery_id)
        if not delivery:
            raise HTTPException(status_code=404, detail=f"Delivery {delivery_id} not found")
    
    context = request.context or DispatchContext()
    result = dispatch_deliveries(db, request.delivery_ids, context, request.constraints)
    
    # Add simulation metadata
    result.optimization_summary["simulation"] = True
    result.optimization_summary["simulation_timestamp"] = datetime.utcnow().isoformat()
    
    return {
        "simulation_result": result,
        "message": "Simulation completed - no assignments were created"
    }