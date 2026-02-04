"""
Seed Supabase database with initial data
Run this after creating the schema in Supabase
"""

import os
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from app.db.supabase_client import get_db_client
from app.core.security import get_password_hash
from app.core.config import settings

def seed_database():
    """Seed Supabase with initial data"""
    
    print("🌱 Seeding Supabase database...")
    
    db = get_db_client()
    
    try:
        # Create sample users
        users_data = [
            {
                "email": "admin@omnifair.ai",
                "username": "admin",
                "password": "admin123",
                "full_name": "System Administrator",
                "role": "admin"
            },
            {
                "email": "dispatcher@omnifair.ai",
                "username": "dispatcher",
                "password": "dispatch123",
                "full_name": "Main Dispatcher",
                "role": "dispatcher"
            },
            {
                "email": "driver@omnifair.ai",
                "username": "driver",
                "password": "driver123",
                "full_name": "John Smith",
                "role": "driver"
            },
            {
                "email": "john.driver@omnifair.ai",
                "username": "john_driver",
                "password": "driver123",
                "full_name": "John Smith",
                "role": "driver"
            },
            {
                "email": "sarah.driver@omnifair.ai",
                "username": "sarah_driver",
                "password": "driver123",
                "full_name": "Sarah Johnson",
                "role": "driver"
            }
        ]
        
        created_users = []
        for user_data in users_data:
            # Check if user exists
            existing = db.get_user_by_email(user_data["email"])
            if existing:
                print(f"✓ User already exists: {user_data['email']}")
                created_users.append(existing)
                continue
            
            # Create user
            hashed_password = get_password_hash(user_data["password"])
            user = db.create_user(
                email=user_data["email"],
                hashed_password=hashed_password,
                role=user_data["role"]
            )
            
            if user:
                # Update username and full_name if table supports it
                try:
                    db.client.table("user").update({
                        "username": user_data.get("username", ""),
                        "full_name": user_data.get("full_name", "")
                    }).eq("id", user["id"]).execute()
                except:
                    pass  # Fields might not exist in schema
                
                print(f"✓ Created user: {user_data['email']}")
                created_users.append(user)
            else:
                print(f"✗ Failed to create user: {user_data['email']}")
        
        # Create sample drivers
        driver_configs = [
            {
                "name": "John Smith",
                "phone": "+1234567890",
                "license_number": "DL001234",
                "vehicle_type": "car",
                "license_plate": "ABC123"
            },
            {
                "name": "Sarah Johnson",
                "phone": "+1234567891",
                "license_number": "DL005678",
                "vehicle_type": "bike",
                "license_plate": "XYZ789"
            },
            {
                "name": "Mike Wilson",
                "phone": "+1234567892",
                "license_number": "DL009012",
                "vehicle_type": "van",
                "license_plate": "DEF456"
            }
        ]
        
        driver_users = [u for u in created_users if u.get("role") == "driver"]
        
        for i, user in enumerate(driver_users[:3]):  # Create up to 3 drivers
            # Check if driver exists
            existing = db.get_driver_by_user_id(user["id"])
            if existing:
                print(f"✓ Driver already exists for user: {user['email']}")
                continue
            
            config = driver_configs[i % len(driver_configs)]
            driver = db.create_driver(
                user_id=user["id"],
                name=config["name"],
                phone=config["phone"],
                vehicle_type=config["vehicle_type"],
                license_plate=config.get("license_plate")
            )
            
            if driver:
                # Update additional fields
                try:
                    db.client.table("driver").update({
                        "license_number": config["license_number"],
                        "current_latitude": 40.7128 + (i * 0.01),
                        "current_longitude": -74.0060 + (i * 0.01),
                        "current_location_lat": 40.7128 + (i * 0.01),
                        "current_location_lng": -74.0060 + (i * 0.01),
                        "status": "available",
                        "is_available": True,
                        "is_verified": True,
                        "rating": 4.5 + (i * 0.1)
                    }).eq("id", driver["id"]).execute()
                except Exception as e:
                    print(f"  Note: Could not update all driver fields: {e}")
                
                print(f"✓ Created driver: {config['name']}")
            else:
                print(f"✗ Failed to create driver for: {user['email']}")
        
        # Create sample deliveries
        deliveries_data = [
            {
                "pickup_address": "123 Main St, New York, NY",
                "pickup_latitude": 40.7128,
                "pickup_longitude": -74.0060,
                "pickup_lat": 40.7128,
                "pickup_lng": -74.0060,
                "delivery_address": "456 Broadway, New York, NY",
                "delivery_latitude": 40.7589,
                "delivery_longitude": -73.9851,
                "delivery_lat": 40.7589,
                "delivery_lng": -73.9851,
                "customer_name": "Alice Cooper",
                "customer_phone": "+1-555-0101",
                "package_weight": 2.5,
                "package_value": 50.0,
                "priority": "normal",
                "estimated_distance": 3.2,
                "base_distance": 3.2,
                "estimated_duration": 10,
                "status": "pending"
            },
            {
                "pickup_address": "789 5th Ave, New York, NY",
                "pickup_latitude": 40.7614,
                "pickup_longitude": -73.9776,
                "pickup_lat": 40.7614,
                "pickup_lng": -73.9776,
                "delivery_address": "321 Wall St, New York, NY",
                "delivery_latitude": 40.7074,
                "delivery_longitude": -74.0113,
                "delivery_lat": 40.7074,
                "delivery_lng": -74.0113,
                "customer_name": "Bob Johnson",
                "customer_phone": "+1-555-0102",
                "package_weight": 1.0,
                "package_value": 25.0,
                "priority": "high",
                "estimated_distance": 4.1,
                "base_distance": 4.1,
                "estimated_duration": 12,
                "status": "pending"
            }
        ]
        
        for delivery_data in deliveries_data:
            delivery = db.create_delivery(delivery_data)
            if delivery:
                print(f"✓ Created delivery: {delivery_data['pickup_address']} → {delivery_data['delivery_address']}")
            else:
                print(f"✗ Failed to create delivery")
        
        print("\n✅ Database seeding completed!")
        
    except Exception as e:
        print(f"\n❌ Error seeding database: {e}")
        import traceback
        traceback.print_exc()
        raise

if __name__ == "__main__":
    seed_database()

