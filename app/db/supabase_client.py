"""
MOCK Supabase Client for OmniFair AI (Demo Mode)
This file mocks the database interactions to allow the application to run without a real database connection.
"""

from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
import random

class Client:
    pass

class MockSupabaseClient:
    def __init__(self):
        print("!!! RUNNING IN MOCK/DEMO MODE !!!")
        self.client = self 
        self.data = [] # For mocking response objects

    def table(self, name):
        return self
    
    def select(self, *args, **kwargs):
        return self
    
    def insert(self, *args, **kwargs):
        return self
    
    def update(self, *args, **kwargs):
        return self
    
    def eq(self, *args, **kwargs):
        return self
    
    def order(self, *args, **kwargs):
        return self
        
    def execute(self):
        # Return different mock data structure based on context? 
        # This is hard to do generically for the raw client access.
        # But the service methods below wrapper it.
        class Response:
            data = []
        return Response()

    # User Management
    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        if email == "admin@omnifair.com":
            return {
                "id": 1,
                "email": "admin@omnifair.com",
                "hashed_password": "$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxwKc.6q.F.1r.1r.1r.1r.1r.1r.", # Mock hash
                "is_active": True,
                "is_superuser": True,
                "role": "admin",
                "full_name": "Admin User"
            }
        return None
    
    def create_user(self, email: str, hashed_password: str, role: str = "driver") -> Optional[Dict[str, Any]]:
        return {"id": random.randint(10, 100), "email": email, "role": role, "is_active": True}

    # Driver Management
    def get_driver_by_user_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        return {
            "id": 1, 
            "user_id": user_id, 
            "name": "Demo Driver", 
            "status": "available",
            "rating": 4.8,
            "total_deliveries": 142
        }

    # Delivery Management
    def get_pending_deliveries(self) -> List[Dict[str, Any]]:
        return [
            {
                "id": 1, "pickup_address": "123 Main St", "delivery_address": "456 Elm St", 
                "status": "pending", "priority": "high", "package_weight": 2.5,
                "created_at": datetime.now().isoformat()
            },
            {
                "id": 2, "pickup_address": "789 Oak Ave", "delivery_address": "321 Pine Rd", 
                "status": "pending", "priority": "normal", "package_weight": 5.0,
                "created_at": datetime.now().isoformat()
            }
        ]
    
    def get_driver_assignments(self, driver_id: int) -> List[Dict[str, Any]]:
        return []

    # Fairness Metrics
    def get_driver_fairness_metrics(self, driver_id: int) -> List[Dict[str, Any]]:
        return [{
            "driver_id": driver_id,
            "fairness_index": 0.95,
            "total_earnings": 1250.50,
            "period_start": (datetime.now() - timedelta(days=7)).isoformat()
        }]

    # Audit Logging
    def log_audit_action(self, action: str, severity: str = "info", context: Optional[Dict[str, Any]] = None, description: str = "") -> bool:
        print(f"[MOCK AUDIT] {action}: {description}")
        return True

    # ML Training Data
    def get_training_data(self, limit: int = 1000) -> List[Dict[str, Any]]:
        return []
        
    # Generic ID Fetch
    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        return self.get_user_by_email("admin@omnifair.com")

# Global instance
_supabase_client = None

def get_db_client():
    global _supabase_client
    if _supabase_client is None:
        _supabase_client = MockSupabaseClient()
    return _supabase_client

def init_supabase():
    print("MOCK Supabase initialized")
    return True