"""
Audit service for logging all system decisions and actions
"""

import logging
from typing import Dict, Any, Optional
from datetime import datetime
from app.db.supabase_client import SupabaseClient
from app.services.fairness_engine import AssignmentResult

logger = logging.getLogger(__name__)

class AuditService:
    """Service for comprehensive audit logging"""
    
    def __init__(self, db: SupabaseClient):
        self.db = db
    
    def log_delivery_created(
        self, 
        delivery: Dict, 
        user_id: str, 
        route_info: Dict
    ):
        """Log delivery creation"""
        
        self.db.log_audit_action(
            action="assignment_created",
            severity="info",
            context={
                "user_id": int(user_id),
                "delivery_id": delivery['id'],
                "inputs": {
                    "pickup_location": {
                        "address": delivery.get('pickup_address'),
                        "lat": delivery.get('pickup_lat') or delivery.get('pickup_latitude'),
                        "lng": delivery.get('pickup_lng') or delivery.get('pickup_longitude')
                    },
                    "delivery_location": {
                        "address": delivery.get('delivery_address'),
                        "lat": delivery.get('delivery_lat') or delivery.get('delivery_latitude'),
                        "lng": delivery.get('delivery_lng') or delivery.get('delivery_longitude')
                    },
                    "package_details": {
                        "weight": delivery.get('package_weight'),
                        "value": delivery.get('package_value'),
                        "priority": delivery.get('priority')
                    },
                    "route_info": route_info
                },
                "outputs": {
                    "delivery_id": delivery['id'],
                    "estimated_difficulty": delivery.get('final_difficulty_score'),
                    "base_pay": delivery.get('base_pay'),
                    "ml_prediction": delivery.get('ml_effort_prediction')
                },
                "reasoning": f"New delivery created from {delivery.get('pickup_address')} to {delivery.get('delivery_address')}"
            },
            description=f"New delivery created from {delivery.get('pickup_address')} to {delivery.get('delivery_address')}"
        )
    
    def log_delivery_assigned(
        self, 
        delivery: Dict, 
        assignment_result: AssignmentResult, 
        user_id: str
    ):
        """Log delivery assignment decision"""
        
        self.db.log_audit_action(
            action="assignment_created",
            severity="info",
            context={
                "user_id": int(user_id),
                "delivery_id": delivery['id'],
                "driver_id": assignment_result.driver_id,
                "inputs": {
                    "delivery_id": delivery['id'],
                    "available_drivers": len(assignment_result.alternative_options) + 1,
                    "difficulty_score": delivery.get('final_difficulty_score'),
                    "traffic_factor": delivery.get('traffic_factor'),
                    "weather_factor": delivery.get('weather_factor')
                },
                "outputs": {
                    "assigned_driver_id": assignment_result.driver_id,
                    "fairness_score": assignment_result.fairness_score,
                    "pay_amount": assignment_result.pay_amount,
                    "alternatives": assignment_result.alternative_options
                },
                "reasoning": assignment_result.explanation,
                "fairness_impact": f"Fairness score: {assignment_result.fairness_score:.2f}"
            },
            description=assignment_result.explanation
        )
    
    def log_status_change(
        self, 
        delivery: Dict, 
        old_status: str, 
        new_status: str, 
        user_id: str
    ):
        """Log delivery status changes"""
        
        self.db.log_audit_action(
            action="assignment_modified",
            severity="info",
            context={
                "user_id": int(user_id),
                "delivery_id": delivery['id'],
                "inputs": {
                    "old_status": old_status,
                    "new_status": new_status,
                    "delivery_id": delivery['id']
                },
                "outputs": {
                    "status_updated": True,
                    "timestamp": datetime.utcnow().isoformat()
                },
                "reasoning": f"Delivery status changed from {old_status} to {new_status}"
            },
            description=f"Delivery status changed from {old_status} to {new_status}"
        )
    
    def log_ml_prediction(
        self, 
        delivery: Dict, 
        prediction: float, 
        confidence: float, 
        shap_values: Dict
    ):
        """Log ML model predictions"""
        
        self.db.log_audit_action(
            action="system_decision",
            severity="info",
            context={
                "delivery_id": delivery['id'],
                "inputs": {
                    "delivery_features": {
                        "distance": delivery.get('base_distance') or delivery.get('estimated_distance'),
                        "weight": delivery.get('package_weight'),
                        "priority": delivery.get('priority'),
                        "traffic_factor": delivery.get('traffic_factor'),
                        "weather_factor": delivery.get('weather_factor')
                    }
                },
                "outputs": {
                    "prediction": prediction,
                    "confidence": confidence
                },
                "reasoning": f"ML model predicted effort factor of {prediction:.2f} with {confidence:.1%} confidence"
            },
            description=f"ML model predicted effort factor of {prediction:.2f} with {confidence:.1%} confidence"
        )
    
    def log_fairness_adjustment(
        self, 
        driver_id: int, 
        adjustment_amount: float, 
        reason: str, 
        user_id: str
    ):
        """Log fairness adjustments"""
        
        self.db.log_audit_action(
            action="fairness_evaluated",
            severity="info",
            context={
                "user_id": int(user_id),
                "driver_id": driver_id,
                "inputs": {
                    "driver_id": driver_id,
                    "adjustment_reason": reason
                },
                "outputs": {
                    "adjustment_amount": adjustment_amount,
                    "applied": True
                },
                "reasoning": f"Fairness adjustment of ${adjustment_amount:.2f}: {reason}",
                "fairness_impact": f"Adjustment: ${adjustment_amount:.2f}"
            },
            description=f"Fairness adjustment of ${adjustment_amount:.2f}: {reason}"
        )
    
    def get_audit_trail(
        self, 
        entity_type: Optional[str] = None,
        entity_id: Optional[int] = None,
        action: Optional[str] = None,
        limit: int = 100
    ) -> list:
        """Get audit trail with optional filtering"""
        
        return self.db.get_audit_trail(entity_type, entity_id, action, limit)