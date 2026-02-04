"""
Database initialization and seeding
"""

import logging
from sqlalchemy.orm import Session
from app.core.security import get_password_hash
from app.models.user import User, UserRole
from app.models.driver import Driver
from app.models.route import Route
from app.models.delivery import Delivery, DeliveryStatus, DeliveryPriority
from app.db.database import SessionLocal

logger = logging.getLogger(__name__)

def init_db() -> None:
    """Initialize database with sample data"""
    
    db = SessionLocal()
    
    try:
        # Create sample users
        create_sample_users(db)
        
        # Create sample drivers
        create_sample_drivers(db)
        
        # Create sample deliveries
        create_sample_deliveries(db)
        
        db.commit()
        logger.info("Database initialized successfully")
        
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        db.rollback()
        raise
    finally:
        db.close()

def create_sample_users(db: Session):
    """Create sample users for testing"""
    
    users = [
        {
            "email": "admin@omnifair.ai",
            "username": "admin",
            "password": "admin123",
            "full_name": "System Administrator",
            "role": UserRole.ADMIN
        },
        {
            "email": "dispatcher@omnifair.ai", 
            "username": "dispatcher",
            "password": "dispatch123",
            "full_name": "Main Dispatcher",
            "role": UserRole.DISPATCHER
        },
        {
            "email": "john.driver@omnifair.ai",
            "username": "john_driver",
            "password": "driver123",
            "full_name": "John Smith",
            "role": UserRole.DRIVER
        },
        {
            "email": "sarah.driver@omnifair.ai",
            "username": "sarah_driver", 
            "password": "driver123",
            "full_name": "Sarah Johnson",
            "role": UserRole.DRIVER
        },
        {
            "email": "mike.driver@omnifair.ai",
            "username": "mike_driver",
            "password": "driver123", 
            "full_name": "Mike Wilson",
            "role": UserRole.DRIVER
        }
    ]
    
    for user_data in users:
        # Check if user already exists
        existing_user = db.query(User).filter(User.email == user_data["email"]).first()
        if existing_user:
            continue
            
        user = User(
            email=user_data["email"],
            username=user_data["username"],
            hashed_password=get_password_hash(user_data["password"]),
            full_name=user_data["full_name"],
            role=user_data["role"],
            is_active=True,
            is_verified=True
        )
        
        db.add(user)
        logger.info(f"Created user: {user_data['username']}")

def create_sample_drivers(db: Session):
    """Create sample driver profiles"""
    
    # Get driver users
    driver_users = db.query(User).filter(User.role == UserRole.DRIVER).all()
    
    driver_configs = [
        {
            "license_number": "DL001234",
            "vehicle_type": "car",
            "vehicle_capacity": 1.0,
            "current_location_lat": 40.7128,
            "current_location_lng": -74.0060
        },
        {
            "license_number": "DL005678", 
            "vehicle_type": "bike",
            "vehicle_capacity": 0.5,
            "current_location_lat": 40.7589,
            "current_location_lng": -73.9851
        },
        {
            "license_number": "DL009012",
            "vehicle_type": "truck", 
            "vehicle_capacity": 2.0,
            "current_location_lat": 40.6892,
            "current_location_lng": -74.0445
        }
    ]
    
    for i, user in enumerate(driver_users):
        # Check if driver profile already exists
        existing_driver = db.query(Driver).filter(Driver.user_id == user.id).first()
        if existing_driver:
            continue
            
        config = driver_configs[i % len(driver_configs)]
        
        driver = Driver(
            user_id=user.id,
            license_number=config["license_number"],
            vehicle_type=config["vehicle_type"],
            vehicle_capacity=config["vehicle_capacity"],
            current_location_lat=config["current_location_lat"],
            current_location_lng=config["current_location_lng"],
            is_available=True,
            total_deliveries=0,
            total_distance=0.0,
            total_earnings=0.0,
            average_rating=5.0,
            current_workload_score=0.0
        )
        
        db.add(driver)
        logger.info(f"Created driver profile for: {user.full_name}")

def create_sample_deliveries(db: Session):
    """Create sample deliveries for testing"""
    
    deliveries = [
        {
            "pickup_address": "123 Main St, New York, NY",
            "pickup_lat": 40.7128,
            "pickup_lng": -74.0060,
            "delivery_address": "456 Broadway, New York, NY", 
            "delivery_lat": 40.7589,
            "delivery_lng": -73.9851,
            "customer_name": "Alice Cooper",
            "customer_phone": "+1-555-0101",
            "package_weight": 2.5,
            "package_value": 50.0,
            "priority": DeliveryPriority.NORMAL,
            "base_distance": 3.2
        },
        {
            "pickup_address": "789 5th Ave, New York, NY",
            "pickup_lat": 40.7614,
            "pickup_lng": -73.9776,
            "delivery_address": "321 Wall St, New York, NY",
            "delivery_lat": 40.7074,
            "delivery_lng": -74.0113,
            "customer_name": "Bob Johnson", 
            "customer_phone": "+1-555-0102",
            "package_weight": 1.0,
            "package_value": 25.0,
            "priority": DeliveryPriority.HIGH,
            "base_distance": 4.1
        },
        {
            "pickup_address": "555 Central Park West, New York, NY",
            "pickup_lat": 40.7829,
            "pickup_lng": -73.9654,
            "delivery_address": "888 Brooklyn Bridge, Brooklyn, NY",
            "delivery_lat": 40.6892,
            "delivery_lng": -73.9442,
            "customer_name": "Carol Davis",
            "customer_phone": "+1-555-0103", 
            "package_weight": 5.0,
            "package_value": 100.0,
            "priority": DeliveryPriority.URGENT,
            "base_distance": 6.8
        }
    ]
    
    for delivery_data in deliveries:
        delivery = Delivery(
            pickup_address=delivery_data["pickup_address"],
            pickup_lat=delivery_data["pickup_lat"],
            pickup_lng=delivery_data["pickup_lng"],
            delivery_address=delivery_data["delivery_address"],
            delivery_lat=delivery_data["delivery_lat"],
            delivery_lng=delivery_data["delivery_lng"],
            customer_name=delivery_data["customer_name"],
            customer_phone=delivery_data["customer_phone"],
            package_weight=delivery_data["package_weight"],
            package_value=delivery_data["package_value"],
            priority=delivery_data["priority"],
            base_distance=delivery_data["base_distance"],
            status=DeliveryStatus.PENDING,
            estimated_duration=int(delivery_data["base_distance"] * 3),  # 3 min per mile
            traffic_factor=1.0,
            weather_factor=1.0,
            final_difficulty_score=1.0,
            base_pay=delivery_data["base_distance"] * 2.50
        )
        
        delivery.total_pay = delivery.base_pay
        
        db.add(delivery)
        logger.info(f"Created delivery: {delivery_data['pickup_address']} → {delivery_data['delivery_address']}")

if __name__ == "__main__":
    init_db()