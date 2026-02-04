"""
Delivery management endpoints - Supabase version
"""

from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
import logging

from app.core.security import get_current_user, require_dispatcher
from app.db.supabase_client import get_db_client
from app.schemas.delivery import (
    DeliveryCreate, DeliveryResponse, DeliveryUpdate, 
    DeliveryAssignment, AssignmentResult
)
from app.services.fairness_engine import FairnessEngine
from app.services.ml_service import MLService
from app.services.external_apis import ExternalAPIService
from app.services.audit_service import AuditService

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/", response_model=DeliveryResponse)
async def create_delivery(
    delivery_data: DeliveryCreate,
    background_tasks: BackgroundTasks,
    current_user: str = Depends(get_current_user),
):
    """Create a new delivery request"""
    
    db = get_db_client()
    
    # Get route information from external APIs
    external_api = ExternalAPIService()
    route_info = await external_api.get_route_info(
        delivery_data.pickup_lat,
        delivery_data.pickup_lng,
        delivery_data.delivery_lat,
        delivery_data.delivery_lng
    )
    
    # Prepare delivery data
    delivery_dict = {
        "pickup_address": delivery_data.pickup_address,
        "pickup_latitude": delivery_data.pickup_lat,
        "pickup_longitude": delivery_data.pickup_lng,
        "pickup_lat": delivery_data.pickup_lat,
        "pickup_lng": delivery_data.pickup_lng,
        "delivery_address": delivery_data.delivery_address,
        "delivery_latitude": delivery_data.delivery_lat,
        "delivery_longitude": delivery_data.delivery_lng,
        "delivery_lat": delivery_data.delivery_lat,
        "delivery_lng": delivery_data.delivery_lng,
        "customer_name": delivery_data.customer_name,
        "customer_phone": delivery_data.customer_phone,
        "package_weight": delivery_data.package_weight,
        "package_value": delivery_data.package_value or 0.0,
        "special_instructions": delivery_data.special_instructions,
        "requested_pickup_time": delivery_data.requested_pickup_time.isoformat() if delivery_data.requested_pickup_time else None,
        "requested_delivery_time": delivery_data.requested_delivery_time.isoformat() if delivery_data.requested_delivery_time else None,
        "priority": delivery_data.priority.value if hasattr(delivery_data.priority, 'value') else delivery_data.priority,
        "base_distance": route_info['distance_miles'],
        "estimated_distance": route_info['distance_miles'],
        "estimated_duration": int(route_info['estimated_duration_minutes']),
        "traffic_factor": route_info['traffic_factor'],
        "weather_factor": route_info['weather_factor'],
        "status": "pending"
    }
    
    # Create delivery in Supabase
    delivery = db.create_delivery(delivery_dict)
    
    if not delivery:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create delivery"
        )
    
    # Calculate initial difficulty and ML prediction
    fairness_engine = FairnessEngine(db)
    difficulty = fairness_engine.calculate_delivery_difficulty(
        delivery, route_info['traffic_factor'], route_info['weather_factor']
    )
    
    # Get ML prediction if model is available
    ml_service = MLService(db)
    ml_prediction, ml_confidence, shap_explanation = ml_service.predict_delivery_effort(
        delivery, None, route_info['traffic_factor'], route_info['weather_factor']
    )
    
    # Calculate base pay
    base_pay = delivery.get('base_distance', route_info['distance_miles']) * 2.50  # $2.50 per mile base
    
    # Update delivery with calculations
    update_data = {
        "final_difficulty_score": difficulty,
        "ml_effort_prediction": ml_prediction,
        "ml_confidence": ml_confidence,
        "shap_explanation": shap_explanation,
        "base_pay": base_pay,
        "total_pay": base_pay
    }
    
    updated_delivery = db.update_delivery(delivery['id'], update_data)
    if updated_delivery:
        delivery = updated_delivery
    
    # Log creation
    audit_service = AuditService(db)
    audit_service.log_delivery_created(delivery, current_user, route_info)
    
    # Schedule auto-assignment if enabled
    if hasattr(delivery_data, 'auto_assign') and delivery_data.auto_assign:
        background_tasks.add_task(auto_assign_delivery, delivery['id'])
    
    # Convert to response - handle datetime parsing
    from app.models.delivery import DeliveryStatus, DeliveryPriority
    
    def parse_datetime(dt_str):
        if not dt_str:
            return None
        if isinstance(dt_str, datetime):
            return dt_str
        try:
            return datetime.fromisoformat(dt_str.replace('Z', '+00:00'))
        except:
            return None
    
    def parse_status(s):
        if isinstance(s, str):
            try:
                return DeliveryStatus(s)
            except:
                return DeliveryStatus.PENDING
        return s
    
    def parse_priority(p):
        if isinstance(p, str):
            try:
                return DeliveryPriority(p)
            except:
                return DeliveryPriority.NORMAL
        return p
    
    return DeliveryResponse(
        id=delivery['id'],
        driver_id=delivery.get('driver_id'),
        route_id=delivery.get('route_id'),
        pickup_address=delivery.get('pickup_address', ''),
        pickup_lat=delivery.get('pickup_lat') or delivery.get('pickup_latitude', 0),
        pickup_lng=delivery.get('pickup_lng') or delivery.get('pickup_longitude', 0),
        delivery_address=delivery.get('delivery_address', ''),
        delivery_lat=delivery.get('delivery_lat') or delivery.get('delivery_latitude', 0),
        delivery_lng=delivery.get('delivery_lng') or delivery.get('delivery_longitude', 0),
        customer_name=delivery.get('customer_name'),
        customer_phone=delivery.get('customer_phone'),
        package_weight=delivery.get('package_weight', 1.0),
        package_value=delivery.get('package_value', 0.0),
        special_instructions=delivery.get('special_instructions'),
        requested_pickup_time=parse_datetime(delivery.get('requested_pickup_time')),
        requested_delivery_time=parse_datetime(delivery.get('requested_delivery_time')),
        estimated_duration=delivery.get('estimated_duration'),
        status=parse_status(delivery.get('status')),
        priority=parse_priority(delivery.get('priority')),
        base_distance=delivery.get('base_distance'),
        estimated_difficulty=delivery.get('estimated_difficulty'),
        traffic_factor=delivery.get('traffic_factor'),
        weather_factor=delivery.get('weather_factor'),
        final_difficulty_score=delivery.get('final_difficulty_score'),
        base_pay=delivery.get('base_pay'),
        difficulty_bonus=delivery.get('difficulty_bonus'),
        fairness_adjustment=delivery.get('fairness_adjustment'),
        total_pay=delivery.get('total_pay'),
        ml_effort_prediction=delivery.get('ml_effort_prediction'),
        ml_confidence=delivery.get('ml_confidence'),
        shap_explanation=delivery.get('shap_explanation'),
        created_at=parse_datetime(delivery.get('created_at')) or datetime.utcnow(),
        assigned_at=parse_datetime(delivery.get('assigned_at')),
        picked_up_at=parse_datetime(delivery.get('picked_up_at')),
        delivered_at=parse_datetime(delivery.get('delivered_at'))
    )

@router.get("/", response_model=List[DeliveryResponse])
async def list_deliveries(
    status_filter: Optional[str] = None,
    priority: Optional[str] = None,
    driver_id: Optional[int] = None,
    limit: int = 50,
    offset: int = 0,
    current_user: str = Depends(get_current_user),
):
    """List deliveries with optional filtering"""
    
    db = get_db_client()
    
    deliveries = db.get_deliveries(
        status=status_filter,
        priority=priority,
        driver_id=driver_id,
        limit=limit,
        offset=offset
    )
    
    # Convert to response models
    from app.models.delivery import DeliveryStatus, DeliveryPriority
    
    def parse_datetime(dt_str):
        if not dt_str:
            return None
        if isinstance(dt_str, datetime):
            return dt_str
        try:
            return datetime.fromisoformat(dt_str.replace('Z', '+00:00'))
        except:
            return None
    
    def parse_status(s):
        if isinstance(s, str):
            try:
                return DeliveryStatus(s)
            except:
                return DeliveryStatus.PENDING
        return s
    
    def parse_priority(p):
        if isinstance(p, str):
            try:
                return DeliveryPriority(p)
            except:
                return DeliveryPriority.NORMAL
        return p
    
    return [
        DeliveryResponse(
            id=d['id'],
            driver_id=d.get('driver_id'),
            route_id=d.get('route_id'),
            pickup_address=d.get('pickup_address', ''),
            pickup_lat=d.get('pickup_lat') or d.get('pickup_latitude', 0),
            pickup_lng=d.get('pickup_lng') or d.get('pickup_longitude', 0),
            delivery_address=d.get('delivery_address', ''),
            delivery_lat=d.get('delivery_lat') or d.get('delivery_latitude', 0),
            delivery_lng=d.get('delivery_lng') or d.get('delivery_longitude', 0),
            customer_name=d.get('customer_name'),
            customer_phone=d.get('customer_phone'),
            package_weight=d.get('package_weight', 1.0),
            package_value=d.get('package_value', 0.0),
            special_instructions=d.get('special_instructions'),
            requested_pickup_time=parse_datetime(d.get('requested_pickup_time')),
            requested_delivery_time=parse_datetime(d.get('requested_delivery_time')),
            estimated_duration=d.get('estimated_duration'),
            status=parse_status(d.get('status')),
            priority=parse_priority(d.get('priority')),
            base_distance=d.get('base_distance'),
            estimated_difficulty=d.get('estimated_difficulty'),
            traffic_factor=d.get('traffic_factor'),
            weather_factor=d.get('weather_factor'),
            final_difficulty_score=d.get('final_difficulty_score'),
            base_pay=d.get('base_pay'),
            difficulty_bonus=d.get('difficulty_bonus'),
            fairness_adjustment=d.get('fairness_adjustment'),
            total_pay=d.get('total_pay'),
            ml_effort_prediction=d.get('ml_effort_prediction'),
            ml_confidence=d.get('ml_confidence'),
            shap_explanation=d.get('shap_explanation'),
            created_at=parse_datetime(d.get('created_at')) or datetime.utcnow(),
            assigned_at=parse_datetime(d.get('assigned_at')),
            picked_up_at=parse_datetime(d.get('picked_up_at')),
            delivered_at=parse_datetime(d.get('delivered_at'))
        )
        for d in deliveries
    ]

@router.get("/{delivery_id}", response_model=DeliveryResponse)
async def get_delivery(
    delivery_id: int,
    current_user: str = Depends(get_current_user),
):
    """Get delivery by ID"""
    
    db = get_db_client()
    
    delivery = db.get_delivery_by_id(delivery_id)
    if not delivery:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Delivery not found"
        )
    
    # Helper functions for parsing
    from app.models.delivery import DeliveryStatus, DeliveryPriority
    
    def parse_datetime(dt_str):
        if not dt_str:
            return None
        if isinstance(dt_str, datetime):
            return dt_str
        try:
            return datetime.fromisoformat(dt_str.replace('Z', '+00:00'))
        except:
            return None
    
    def parse_status(s):
        if isinstance(s, str):
            try:
                return DeliveryStatus(s)
            except:
                return DeliveryStatus.PENDING
        return s
    
    def parse_priority(p):
        if isinstance(p, str):
            try:
                return DeliveryPriority(p)
            except:
                return DeliveryPriority.NORMAL
        return p
    
    return DeliveryResponse(
        id=delivery['id'],
        driver_id=delivery.get('driver_id'),
        route_id=delivery.get('route_id'),
        pickup_address=delivery.get('pickup_address', ''),
        pickup_lat=delivery.get('pickup_lat') or delivery.get('pickup_latitude', 0),
        pickup_lng=delivery.get('pickup_lng') or delivery.get('pickup_longitude', 0),
        delivery_address=delivery.get('delivery_address', ''),
        delivery_lat=delivery.get('delivery_lat') or delivery.get('delivery_latitude', 0),
        delivery_lng=delivery.get('delivery_lng') or delivery.get('delivery_longitude', 0),
        customer_name=delivery.get('customer_name'),
        customer_phone=delivery.get('customer_phone'),
        package_weight=delivery.get('package_weight', 1.0),
        package_value=delivery.get('package_value', 0.0),
        special_instructions=delivery.get('special_instructions'),
        requested_pickup_time=parse_datetime(delivery.get('requested_pickup_time')),
        requested_delivery_time=parse_datetime(delivery.get('requested_delivery_time')),
        estimated_duration=delivery.get('estimated_duration'),
        status=parse_status(delivery.get('status')),
        priority=parse_priority(delivery.get('priority')),
        base_distance=delivery.get('base_distance'),
        estimated_difficulty=delivery.get('estimated_difficulty'),
        traffic_factor=delivery.get('traffic_factor'),
        weather_factor=delivery.get('weather_factor'),
        final_difficulty_score=delivery.get('final_difficulty_score'),
        base_pay=delivery.get('base_pay'),
        difficulty_bonus=delivery.get('difficulty_bonus'),
        fairness_adjustment=delivery.get('fairness_adjustment'),
        total_pay=delivery.get('total_pay'),
        ml_effort_prediction=delivery.get('ml_effort_prediction'),
        ml_confidence=delivery.get('ml_confidence'),
        shap_explanation=delivery.get('shap_explanation'),
        created_at=parse_datetime(delivery.get('created_at')) or datetime.utcnow(),
        assigned_at=parse_datetime(delivery.get('assigned_at')),
        picked_up_at=parse_datetime(delivery.get('picked_up_at')),
        delivered_at=parse_datetime(delivery.get('delivered_at'))
    )

@router.post("/{delivery_id}/assign", response_model=AssignmentResult)
async def assign_delivery(
    delivery_id: int,
    assignment_data: DeliveryAssignment,
    current_user: str = Depends(require_dispatcher),
):
    """Assign delivery to a driver using fairness-aware optimization"""
    
    db = get_db_client()
    
    # Get delivery
    delivery = db.get_delivery_by_id(delivery_id)
    if not delivery:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Delivery not found"
        )
    
    if delivery.get('status') != 'pending':
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Delivery is not in pending status"
        )
    
    # Get available drivers
    available_drivers = db.get_all_drivers(available_only=True)
    
    if assignment_data.driver_ids:
        # Filter to specific drivers
        available_drivers = [d for d in available_drivers if d['id'] in assignment_data.driver_ids]
    
    if not available_drivers:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No available drivers found"
        )
    
    # Use fairness engine to make assignment
    fairness_engine = FairnessEngine(db)
    assignment_result = fairness_engine.assign_delivery_fairly(
        delivery, 
        available_drivers,
        delivery.get('traffic_factor', 1.0),
        delivery.get('weather_factor', 1.0)
    )
    
    # Update delivery
    update_data = {
        "driver_id": assignment_result.driver_id,
        "status": "assigned",
        "total_pay": assignment_result.pay_amount,
        "assigned_at": datetime.utcnow().isoformat()
    }
    
    db.update_delivery(delivery_id, update_data)
    
    # Update driver workload
    assigned_driver = db.get_driver_by_id(assignment_result.driver_id)
    if assigned_driver:
        new_workload = (assigned_driver.get('current_workload_score', 0.0) + 
                       delivery.get('final_difficulty_score', 1.0))
        db.update_driver(assignment_result.driver_id, {
            "current_workload_score": new_workload
        })
    
    # Create assignment record
    difficulty_score = delivery.get('final_difficulty_score', 0.5)
    if difficulty_score > 0.75:
        difficulty_level = "L4"
    elif difficulty_score > 0.5:
        difficulty_level = "L3"
    elif difficulty_score > 0.25:
        difficulty_level = "L2"
    else:
        difficulty_level = "L1"
    
    db.create_assignment(
        driver_id=assignment_result.driver_id,
        delivery_id=delivery_id,
        difficulty_data={
            "score": difficulty_score,
            "level": difficulty_level,
            "fairness_score": assignment_result.fairness_score,
            "base_pay": delivery.get('base_pay', 0),
            "final_pay": assignment_result.pay_amount,
            "explanation": assignment_result.explanation,
            "metadata": {
                "alternative_options": assignment_result.alternative_options
            }
        }
    )
    
    # Log assignment
    audit_service = AuditService(db)
    audit_service.log_delivery_assigned(delivery, assignment_result, current_user)
    
    return AssignmentResult(
        delivery_id=delivery['id'],
        driver_id=assignment_result.driver_id,
        fairness_score=assignment_result.fairness_score,
        pay_amount=assignment_result.pay_amount,
        explanation=assignment_result.explanation,
        alternative_options=assignment_result.alternative_options
    )

@router.put("/{delivery_id}/status", response_model=DeliveryResponse)
async def update_delivery_status(
    delivery_id: int,
    status_update: DeliveryUpdate,
    current_user: str = Depends(get_current_user),
):
    """Update delivery status"""
    
    db = get_db_client()
    
    delivery = db.get_delivery_by_id(delivery_id)
    if not delivery:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Delivery not found"
        )
    
    # Update status and timestamps
    old_status = delivery.get('status')
    new_status = status_update.status.value if hasattr(status_update.status, 'value') else status_update.status
    
    update_data = {"status": new_status}
    
    now = datetime.utcnow().isoformat()
    
    if new_status == 'in_progress' and not delivery.get('picked_up_at'):
        update_data["picked_up_at"] = now
    elif new_status == 'completed' and not delivery.get('delivered_at'):
        update_data["delivered_at"] = now
        
        # Update driver workload (reduce after completion)
        if delivery.get('driver_id'):
            driver = db.get_driver_by_id(delivery['driver_id'])
            if driver:
                new_workload = max(
                    0, driver.get('current_workload_score', 0) - delivery.get('final_difficulty_score', 1.0)
                )
                db.update_driver(delivery['driver_id'], {
                    "current_workload_score": new_workload,
                    "total_deliveries": driver.get('total_deliveries', 0) + 1,
                    "total_distance": driver.get('total_distance', 0) + delivery.get('base_distance', 0),
                    "total_earnings": driver.get('total_earnings', 0) + delivery.get('total_pay', 0)
                })
    
    updated_delivery = db.update_delivery(delivery_id, update_data)
    
    # Log status change
    audit_service = AuditService(db)
    audit_service.log_status_change(delivery, old_status, new_status, current_user)
    
    if not updated_delivery:
        updated_delivery = db.get_delivery_by_id(delivery_id)
    
    # Helper functions for parsing
    from app.models.delivery import DeliveryStatus, DeliveryPriority
    
    def parse_datetime(dt_str):
        if not dt_str:
            return None
        if isinstance(dt_str, datetime):
            return dt_str
        try:
            return datetime.fromisoformat(dt_str.replace('Z', '+00:00'))
        except:
            return None
    
    def parse_status(s):
        if isinstance(s, str):
            try:
                return DeliveryStatus(s)
            except:
                return DeliveryStatus.PENDING
        return s
    
    def parse_priority(p):
        if isinstance(p, str):
            try:
                return DeliveryPriority(p)
            except:
                return DeliveryPriority.NORMAL
        return p
    
    return DeliveryResponse(
        id=updated_delivery['id'],
        driver_id=updated_delivery.get('driver_id'),
        route_id=updated_delivery.get('route_id'),
        pickup_address=updated_delivery.get('pickup_address', ''),
        pickup_lat=updated_delivery.get('pickup_lat') or updated_delivery.get('pickup_latitude', 0),
        pickup_lng=updated_delivery.get('pickup_lng') or updated_delivery.get('pickup_longitude', 0),
        delivery_address=updated_delivery.get('delivery_address', ''),
        delivery_lat=updated_delivery.get('delivery_lat') or updated_delivery.get('delivery_latitude', 0),
        delivery_lng=updated_delivery.get('delivery_lng') or updated_delivery.get('delivery_longitude', 0),
        customer_name=updated_delivery.get('customer_name'),
        customer_phone=updated_delivery.get('customer_phone'),
        package_weight=updated_delivery.get('package_weight', 1.0),
        package_value=updated_delivery.get('package_value', 0.0),
        special_instructions=updated_delivery.get('special_instructions'),
        requested_pickup_time=parse_datetime(updated_delivery.get('requested_pickup_time')),
        requested_delivery_time=parse_datetime(updated_delivery.get('requested_delivery_time')),
        estimated_duration=updated_delivery.get('estimated_duration'),
        status=parse_status(updated_delivery.get('status')),
        priority=parse_priority(updated_delivery.get('priority')),
        base_distance=updated_delivery.get('base_distance'),
        estimated_difficulty=updated_delivery.get('estimated_difficulty'),
        traffic_factor=updated_delivery.get('traffic_factor'),
        weather_factor=updated_delivery.get('weather_factor'),
        final_difficulty_score=updated_delivery.get('final_difficulty_score'),
        base_pay=updated_delivery.get('base_pay'),
        difficulty_bonus=updated_delivery.get('difficulty_bonus'),
        fairness_adjustment=updated_delivery.get('fairness_adjustment'),
        total_pay=updated_delivery.get('total_pay'),
        ml_effort_prediction=updated_delivery.get('ml_effort_prediction'),
        ml_confidence=updated_delivery.get('ml_confidence'),
        shap_explanation=updated_delivery.get('shap_explanation'),
        created_at=parse_datetime(updated_delivery.get('created_at')) or datetime.utcnow(),
        assigned_at=parse_datetime(updated_delivery.get('assigned_at')),
        picked_up_at=parse_datetime(updated_delivery.get('picked_up_at')),
        delivered_at=parse_datetime(updated_delivery.get('delivered_at'))
    )

@router.get("/{delivery_id}/explanation")
async def get_delivery_explanation(
    delivery_id: int,
    current_user: str = Depends(get_current_user),
):
    """Get detailed explanation for delivery assignment and pay calculation"""
    
    db = get_db_client()
    
    delivery = db.get_delivery_by_id(delivery_id)
    if not delivery:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Delivery not found"
        )
    
    # Generate comprehensive explanation
    fairness_engine = FairnessEngine(db)
    
    explanation = {
        "delivery_id": delivery['id'],
        "difficulty_analysis": {
            "base_difficulty": delivery.get('final_difficulty_score'),
            "factors": {
                "distance": f"{delivery.get('base_distance', 0):.1f} miles",
                "traffic": f"{delivery.get('traffic_factor', 1.0):.1f}x normal",
                "weather": f"{delivery.get('weather_factor', 1.0):.1f}x normal",
                "priority": delivery.get('priority'),
                "package_weight": f"{delivery.get('package_weight', 0):.1f} lbs"
            }
        },
        "pay_breakdown": {
            "base_pay": delivery.get('base_pay'),
            "difficulty_bonus": delivery.get('difficulty_bonus', 0),
            "fairness_adjustment": delivery.get('fairness_adjustment', 0),
            "total_pay": delivery.get('total_pay')
        },
        "ml_prediction": {
            "effort_prediction": delivery.get('ml_effort_prediction'),
            "confidence": delivery.get('ml_confidence'),
            "explanation": delivery.get('shap_explanation')
        }
    }
    
    if delivery.get('driver_id'):
        driver = db.get_driver_by_id(delivery['driver_id'])
        if driver:
            driver_metrics = fairness_engine.get_driver_fairness_metrics(driver)
            explanation["driver_fairness"] = {
                "workload_score": driver_metrics.workload_score,
                "difficulty_average": driver_metrics.difficulty_average,
                "recent_assignments": driver_metrics.recent_assignments,
                "explanation": driver_metrics.explanation
            }
    
    return explanation

async def auto_assign_delivery(delivery_id: int):
    """Background task to automatically assign delivery"""
    try:
        db = get_db_client()
        delivery = db.get_delivery_by_id(delivery_id)
        if not delivery or delivery.get('status') != 'pending':
            return
        
        # Get available drivers
        available_drivers = db.get_all_drivers(available_only=True)
        if not available_drivers:
            return
        
        # Use fairness engine
        fairness_engine = FairnessEngine(db)
        assignment_result = fairness_engine.assign_delivery_fairly(
            delivery, available_drivers,
            delivery.get('traffic_factor', 1.0),
            delivery.get('weather_factor', 1.0)
        )
        
        # Update delivery
        db.update_delivery(delivery_id, {
            "driver_id": assignment_result.driver_id,
            "status": "assigned",
            "total_pay": assignment_result.pay_amount,
            "assigned_at": datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Auto-assignment failed for delivery {delivery_id}: {e}")
