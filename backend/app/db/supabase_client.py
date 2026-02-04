"""
Supabase Client Configuration for OmniFair AI
This replaces the direct PostgreSQL connection with Supabase integration
"""

import os
from supabase import create_client, Client
from typing import Optional, Dict, Any, List
import json
from datetime import datetime
from app.core.config import settings

class SupabaseClient:
    def __init__(self):
        # Use config settings first, fallback to environment variables
        self.supabase_url = settings.SUPABASE_URL or os.getenv("SUPABASE_URL", "")
        self.supabase_key = settings.SUPABASE_KEY or os.getenv("SUPABASE_KEY", "")
        
        if not self.supabase_url or not self.supabase_key:
            raise ValueError("SUPABASE_URL and SUPABASE_KEY must be set in environment variables or config")
            
        self.client: Client = create_client(self.supabase_url, self.supabase_key)
    
    # User Management
    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get user by email"""
        try:
            response = self.client.table("user").select("*").eq("email", email).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error fetching user: {e}")
            return None
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Get user by ID"""
        try:
            response = self.client.table("user").select("*").eq("id", user_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error fetching user by ID: {e}")
            return None
    
    def create_user(self, email: str, hashed_password: str, role: str = "driver") -> Optional[Dict[str, Any]]:
        """Create a new user"""
        try:
            user_data = {
                "email": email,
                "hashed_password": hashed_password,
                "role": role,
                "is_active": True,
                "is_superuser": role == "admin"
            }
            response = self.client.table("user").insert(user_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error creating user: {e}")
            return None
    
    # Driver Management
    def get_driver_by_user_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Get driver profile by user ID"""
        try:
            response = self.client.table("driver").select("*").eq("user_id", user_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error fetching driver: {e}")
            return None
    
    def create_driver(self, user_id: int, name: str, phone: str, vehicle_type: str, 
                     license_plate: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Create driver profile"""
        try:
            driver_data = {
                "user_id": user_id,
                "name": name,
                "phone": phone,
                "vehicle_type": vehicle_type,
                "license_plate": license_plate,
                "status": "offline",
                "is_verified": False,
                "rating": 5.0,
                "total_deliveries": 0
            }
            response = self.client.table("driver").insert(driver_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error creating driver: {e}")
            return None
    
    def update_driver_location(self, driver_id: int, latitude: float, longitude: float) -> bool:
        """Update driver's current location"""
        try:
            response = self.client.table("driver").update({
                "current_latitude": latitude,
                "current_longitude": longitude
            }).eq("id", driver_id).execute()
            return len(response.data) > 0
        except Exception as e:
            print(f"Error updating driver location: {e}")
            return False
    
    def update_driver_status(self, driver_id: int, status: str) -> bool:
        """Update driver status"""
        try:
            response = self.client.table("driver").update({
                "status": status
            }).eq("id", driver_id).execute()
            return len(response.data) > 0
        except Exception as e:
            print(f"Error updating driver status: {e}")
            return False
    
    # Delivery Management
    def get_pending_deliveries(self) -> List[Dict[str, Any]]:
        """Get all pending deliveries"""
        try:
            response = self.client.table("delivery").select("*").eq("status", "pending").execute()
            return response.data
        except Exception as e:
            print(f"Error fetching pending deliveries: {e}")
            return []
    
    def create_delivery(self, delivery_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create a new delivery"""
        try:
            # Normalize field names - handle both naming conventions
            normalized_data = dict(delivery_data)
            
            # Map alternative field names to standard names
            field_mapping = {
                "pickup_lat": "pickup_latitude",
                "pickup_lng": "pickup_longitude",
                "delivery_lat": "delivery_latitude",
                "delivery_lng": "delivery_longitude",
                "base_distance": "estimated_distance"
            }
            
            # Apply mappings (keep both for compatibility)
            for alt_name, std_name in field_mapping.items():
                if alt_name in normalized_data and std_name not in normalized_data:
                    normalized_data[std_name] = normalized_data[alt_name]
                elif std_name in normalized_data and alt_name not in normalized_data:
                    normalized_data[alt_name] = normalized_data[std_name]
            
            # Set defaults for optional fields
            normalized_data.setdefault("package_weight", 1.0)
            normalized_data.setdefault("estimated_distance", normalized_data.get("base_distance", 5.0))
            normalized_data.setdefault("estimated_duration", 30)
            normalized_data.setdefault("customer_name", "")
            normalized_data.setdefault("customer_phone", "")
            normalized_data.setdefault("status", "pending")
            normalized_data.setdefault("priority", "normal")
            
            # Ensure both naming conventions are present
            if "pickup_latitude" in normalized_data:
                normalized_data.setdefault("pickup_lat", normalized_data["pickup_latitude"])
            if "pickup_longitude" in normalized_data:
                normalized_data.setdefault("pickup_lng", normalized_data["pickup_longitude"])
            if "delivery_latitude" in normalized_data:
                normalized_data.setdefault("delivery_lat", normalized_data["delivery_latitude"])
            if "delivery_longitude" in normalized_data:
                normalized_data.setdefault("delivery_lng", normalized_data["delivery_longitude"])
            if "estimated_distance" in normalized_data:
                normalized_data.setdefault("base_distance", normalized_data["estimated_distance"])
            
            response = self.client.table("delivery").insert(normalized_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error creating delivery: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def update_delivery_status(self, delivery_id: int, status: str) -> bool:
        """Update delivery status"""
        try:
            response = self.client.table("delivery").update({
                "status": status,
                "updated_at": datetime.utcnow().isoformat()
            }).eq("id", delivery_id).execute()
            return len(response.data) > 0
        except Exception as e:
            print(f"Error updating delivery status: {e}")
            return False
    
    # Assignment Management
    def create_assignment(self, driver_id: int, delivery_id: int, 
                         difficulty_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create a new assignment"""
        try:
            assignment_data = {
                "driver_id": driver_id,
                "delivery_id": delivery_id,
                "difficulty_score": difficulty_data.get("score", 0.5),
                "difficulty_level": difficulty_data.get("level", "L2"),
                "fairness_score": difficulty_data.get("fairness_score", 0.8),
                "base_pay": difficulty_data.get("base_pay", 15.0),
                "final_pay": difficulty_data.get("final_pay", 15.0),
                "explanation": difficulty_data.get("explanation", ""),
                "reasoning_metadata": difficulty_data.get("metadata", {})
            }
            
            response = self.client.table("assignment").insert(assignment_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error creating assignment: {e}")
            return None
    
    def get_driver_assignments(self, driver_id: int) -> List[Dict[str, Any]]:
        """Get all assignments for a driver"""
        try:
            response = self.client.table("assignment").select("*").eq("driver_id", driver_id).execute()
            return response.data
        except Exception as e:
            print(f"Error fetching driver assignments: {e}")
            return []
    
    def update_assignment_status(self, assignment_id: int, status: str, 
                               additional_data: Optional[Dict[str, Any]] = None) -> bool:
        """Update assignment status and optional additional data"""
        try:
            update_data = {"status": status}
            
            if additional_data:
                update_data.update(additional_data)
                
            if status == "accepted":
                update_data["accepted_at"] = datetime.utcnow().isoformat()
            elif status == "in_progress":
                update_data["started_at"] = datetime.utcnow().isoformat()
            elif status == "completed":
                update_data["completed_at"] = datetime.utcnow().isoformat()
            
            response = self.client.table("assignment").update(update_data).eq("id", assignment_id).execute()
            return len(response.data) > 0
        except Exception as e:
            print(f"Error updating assignment: {e}")
            return False
    
    # Fairness Metrics
    def create_fairness_metric(self, driver_id: int, metrics_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create fairness metrics for a driver"""
        try:
            # Calculate period (last 7 days)
            period_end = datetime.utcnow()
            period_start = period_end.replace(day=period_end.day - 7)
            
            metric_data = {
                "driver_id": driver_id,
                "period_start": period_start.isoformat(),
                "period_end": period_end.isoformat(),
                "total_assignments": metrics_data.get("total_assignments", 0),
                "total_distance": metrics_data.get("total_distance", 0.0),
                "total_duration": metrics_data.get("total_duration", 0),
                "total_earnings": metrics_data.get("total_earnings", 0.0),
                "l1_count": metrics_data.get("l1_count", 0),
                "l2_count": metrics_data.get("l2_count", 0),
                "l3_count": metrics_data.get("l3_count", 0),
                "l4_count": metrics_data.get("l4_count", 0),
                "average_difficulty": metrics_data.get("average_difficulty", 0.0),
                "extreme_route_count": metrics_data.get("extreme_route_count", 0),
                "fatigue_score": metrics_data.get("fatigue_score", 0.0),
                "fairness_index": metrics_data.get("fairness_index", 1.0),
                "consecutive_difficult_days": metrics_data.get("consecutive_difficult_days", 0),
                "rest_periods": metrics_data.get("rest_periods", 0),
                "overtime_hours": metrics_data.get("overtime_hours", 0.0),
                "calculation_metadata": metrics_data.get("metadata", {})
            }
            
            response = self.client.table("fairness_metric").insert(metric_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error creating fairness metric: {e}")
            return None
    
    def get_driver_fairness_metrics(self, driver_id: int) -> List[Dict[str, Any]]:
        """Get fairness metrics for a driver"""
        try:
            response = self.client.table("fairness_metric").select("*").eq("driver_id", driver_id).order("calculated_at", desc=True).execute()
            return response.data
        except Exception as e:
            print(f"Error fetching fairness metrics: {e}")
            return []
    
    # Audit Logging
    def log_audit_action(self, action: str, severity: str = "info", 
                        context: Optional[Dict[str, Any]] = None,
                        description: str = "") -> bool:
        """Log an audit action"""
        try:
            audit_data = {
                "action": action,
                "severity": severity,
                "description": description,
                "inputs": context.get("inputs", {}) if context else {},
                "outputs": context.get("outputs", {}) if context else {},
                "reasoning": context.get("reasoning", "") if context else "",
                "bias_score": context.get("bias_score") if context else None,
                "fairness_impact": context.get("fairness_impact") if context else None,
                "user_id": context.get("user_id") if context else None,
                "driver_id": context.get("driver_id") if context else None,
                "delivery_id": context.get("delivery_id") if context else None,
                "assignment_id": context.get("assignment_id") if context else None
            }
            
            response = self.client.table("audit_log").insert(audit_data).execute()
            return len(response.data) > 0
        except Exception as e:
            print(f"Error logging audit action: {e}")
            return False
    
    def get_audit_trail(self, entity_type: Optional[str] = None, entity_id: Optional[int] = None,
                       action: Optional[str] = None, limit: int = 100) -> List[Dict[str, Any]]:
        """Get audit trail with optional filtering"""
        try:
            query = self.client.table("audit_log").select("*")
            
            if entity_type:
                query = query.eq("entity_type", entity_type)
            if entity_id:
                query = query.eq("entity_id", entity_id)
            if action:
                query = query.eq("action", action)
            
            response = query.order("created_at", desc=True).limit(limit).execute()
            return response.data
        except Exception as e:
            print(f"Error fetching audit trail: {e}")
            return []
    
    # Additional Delivery Methods
    def get_delivery_by_id(self, delivery_id: int) -> Optional[Dict[str, Any]]:
        """Get delivery by ID"""
        try:
            response = self.client.table("delivery").select("*").eq("id", delivery_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error fetching delivery: {e}")
            return None
    
    def get_deliveries(self, status: Optional[str] = None, priority: Optional[str] = None, 
                      driver_id: Optional[int] = None, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        """Get deliveries with optional filtering"""
        try:
            query = self.client.table("delivery").select("*")
            
            if status:
                query = query.eq("status", status)
            if priority:
                query = query.eq("priority", priority)
            if driver_id:
                query = query.eq("driver_id", driver_id)
            
            response = query.range(offset, offset + limit - 1).execute()
            return response.data
        except Exception as e:
            print(f"Error fetching deliveries: {e}")
            return []
    
    def update_delivery(self, delivery_id: int, update_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update delivery"""
        try:
            response = self.client.table("delivery").update(update_data).eq("id", delivery_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error updating delivery: {e}")
            return None
    
    # Driver Methods
    def get_all_drivers(self, available_only: bool = False, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
        """Get all drivers"""
        try:
            query = self.client.table("driver").select("*")
            
            if available_only:
                query = query.eq("is_available", True)
            
            response = query.range(offset, offset + limit - 1).execute()
            return response.data
        except Exception as e:
            print(f"Error fetching drivers: {e}")
            return []
    
    def get_driver_by_id(self, driver_id: int) -> Optional[Dict[str, Any]]:
        """Get driver by ID"""
        try:
            response = self.client.table("driver").select("*").eq("id", driver_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error fetching driver: {e}")
            return None
    
    def update_driver(self, driver_id: int, update_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update driver"""
        try:
            response = self.client.table("driver").update(update_data).eq("id", driver_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error updating driver: {e}")
            return None
    
    def get_driver_deliveries(self, driver_id: int, status: Optional[List[str]] = None, limit: int = 50) -> List[Dict[str, Any]]:
        """Get deliveries for a driver"""
        try:
            query = self.client.table("delivery").select("*").eq("driver_id", driver_id)
            
            if status:
                # Supabase filter: use .in_() for array values
                if len(status) == 1:
                    query = query.eq("status", status[0])
                else:
                    # Build OR filter for multiple statuses
                    filters = "status.in.(" + ",".join(status) + ")"
                    query = query.filter("status", "in", f"({','.join(status)})")
            
            response = query.limit(limit).order("created_at", desc=True).execute()
            deliveries = response.data if response.data else []
            
            # Filter by status in Python if Supabase filter didn't work
            if status and deliveries:
                deliveries = [d for d in deliveries if d.get('status') in status]
            
            return deliveries
        except Exception as e:
            print(f"Error fetching driver deliveries: {e}")
            # Fallback: get all and filter in Python
            try:
                all_deliveries = self.client.table("delivery").select("*").eq("driver_id", driver_id).limit(limit * 2).execute()
                deliveries = all_deliveries.data if all_deliveries.data else []
                if status:
                    deliveries = [d for d in deliveries if d.get('status') in status]
                return deliveries[:limit]
            except:
                return []
    
    # ML Training Data Collection
    def get_training_data(self, limit: int = 1000) -> List[Dict[str, Any]]:
        """Get data for ML model training"""
        try:
            # Get completed assignments with related data
            assignments = self.client.table("assignment").select("""
                *,
                delivery(*),
                driver(id, vehicle_type, rating, total_deliveries, current_workload_score)
            """).eq("status", "completed").limit(limit).execute()
            return assignments.data if assignments.data else []
        except Exception as e:
            print(f"Error fetching training data: {e}")
            return []

# Global instance
supabase_client = None

# Convenience functions
def get_db_client():
    """Get the Supabase client instance"""
    global supabase_client
    if supabase_client is None:
        supabase_client = SupabaseClient()
    return supabase_client

def init_supabase():
    """Initialize Supabase connection"""
    try:
        client = get_db_client()
        # Test connection by fetching a user
        test_user = client.get_user_by_email("admin@omnifair.ai")
        if test_user:
            print("✅ Supabase connection successful!")
            return True
        else:
            print("⚠️  Supabase connected but no test user found")
            return True
    except Exception as e:
        print(f"❌ Supabase connection failed: {e}")
        return False