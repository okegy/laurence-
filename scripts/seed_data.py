#!/usr/bin/env python3
"""
Seed script to populate the database with realistic test data
"""
import sys
from pathlib import Path

# Add the project root to the Python path
sys.path.append(str(Path(__file__).resolve().parents[1]))

from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app import crud, schemas
from app.models.user import UserRole
from app.models.driver import VehicleType, DriverStatus
from app.models.delivery import DeliveryPriority
import random
from datetime import datetime, timedelta

def create_test_users_and_drivers(db: Session):
    """Create test users and drivers"""
    
    # Create admin user
    admin_user = schemas.UserCreate(
        email="admin@omnifair.com",
        password="admin123",
        role=UserRole.ADMIN,
        is_superuser=True
    )
    admin = crud.user.create(db, obj_in=admin_user)
    print(f"Created admin user: {admin.email}")
    
    # Create dispatcher user
    dispatcher_user = schemas.UserCreate(
        email="dispatcher@omnifair.com",
        password="dispatcher123",
        role=UserRole.DISPATCHER
    )
    dispatcher = crud.user.create(db, obj_in=dispatcher_user)
    print(f"Created dispatcher user: {dispatcher.email}")
    
    # Create driver users and profiles
    driver_data = [
        {"name": "John Smith", "phone": "+1234567890", "vehicle": VehicleType.BIKE, "plate": "BK001"},
        {"name": "Maria Garcia", "phone": "+1234567891", "vehicle": VehicleType.SCOOTER, "plate": "SC001"},
        {"name": "David Chen", "phone": "+1234567892", "vehicle": VehicleType.CAR, "plate": "CAR001"},
        {"name": "Sarah Johnson", "phone": "+1234567893", "vehicle": VehicleType.BIKE, "plate": "BK002"},
        {"name": "Ahmed Hassan", "phone": "+1234567894", "vehicle": VehicleType.VAN, "plate": "VAN001"},
        {"name": "Lisa Wong", "phone": "+1234567895", "vehicle": VehicleType.SCOOTER, "plate": "SC002"},
        {"name": "Carlos Rodriguez", "phone": "+1234567896", "vehicle": VehicleType.CAR, "plate": "CAR002"},
        {"name": "Emma Thompson", "phone": "+1234567897", "vehicle": VehicleType.BIKE, "plate": "BK003"},
    ]
    
    drivers = []
    for i, driver_info in enumerate(driver_data):
        # Create user
        user = schemas.UserCreate(
            email=f"driver{i+1}@omnifair.com",
            password="driver123",
            role=UserRole.DRIVER
        )
        created_user = crud.user.create(db, obj_in=user)
        
        # Create driver profile
        driver = schemas.DriverCreate(
            user_id=created_user.id,
            name=driver_info["name"],
            phone=driver_info["phone"],
            vehicle_type=driver_info["vehicle"],
            license_plate=driver_info["plate"],
            current_latitude=40.7128 + random.uniform(-0.1, 0.1),  # NYC area
            current_longitude=-74.0060 + random.uniform(-0.1, 0.1),
            status=random.choice([DriverStatus.AVAILABLE, DriverStatus.OFFLINE]),
            is_verified=True,
            rating=round(random.uniform(4.0, 5.0), 1),
            total_deliveries=random.randint(50, 500)
        )
        created_driver = crud.driver.create(db, obj_in=driver)
        drivers.append(created_driver)
        print(f"Created driver: {driver_info['name']} ({driver_info['vehicle'].value})")
    
    return drivers

def create_test_deliveries(db: Session):
    """Create test deliveries"""
    
    # NYC area coordinates for realistic addresses
    pickup_locations = [
        {"addr": "123 Broadway, New York, NY", "lat": 40.7589, "lng": -73.9851},
        {"addr": "456 5th Avenue, New York, NY", "lat": 40.7614, "lng": -73.9776},
        {"addr": "789 Madison Ave, New York, NY", "lat": 40.7614, "lng": -73.9776},
        {"addr": "321 Park Ave, New York, NY", "lat": 40.7589, "lng": -73.9851},
        {"addr": "654 Lexington Ave, New York, NY", "lat": 40.7589, "lng": -73.9851},
    ]
    
    delivery_locations = [
        {"addr": "100 Wall Street, New York, NY", "lat": 40.7074, "lng": -74.0113},
        {"addr": "200 West Street, New York, NY", "lat": 40.7157, "lng": -74.0143},
        {"addr": "300 East River Dr, New York, NY", "lat": 40.7505, "lng": -73.9934},
        {"addr": "400 Central Park West, New York, NY", "lat": 40.7829, "lng": -73.9654},
        {"addr": "500 Brooklyn Bridge, Brooklyn, NY", "lat": 40.7061, "lng": -73.9969},
        {"addr": "600 Queens Blvd, Queens, NY", "lat": 40.7282, "lng": -73.7949},
    ]
    
    customer_names = [
        "Alice Johnson", "Bob Wilson", "Carol Davis", "David Brown", 
        "Eva Martinez", "Frank Taylor", "Grace Lee", "Henry Clark"
    ]
    
    deliveries = []
    for i in range(20):  # Create 20 test deliveries
        pickup = random.choice(pickup_locations)
        delivery_loc = random.choice(delivery_locations)
        
        # Calculate rough distance (simplified)
        distance = abs(pickup["lat"] - delivery_loc["lat"]) + abs(pickup["lng"] - delivery_loc["lng"])
        distance_km = distance * 111  # Rough conversion to km
        
        delivery = schemas.DeliveryCreate(
            pickup_address=pickup["addr"],
            pickup_latitude=pickup["lat"],
            pickup_longitude=pickup["lng"],
            delivery_address=delivery_loc["addr"],
            delivery_latitude=delivery_loc["lat"],
            delivery_longitude=delivery_loc["lng"],
            package_weight=round(random.uniform(0.5, 15.0), 1),
            package_dimensions={"length": random.randint(10, 50), "width": random.randint(10, 30), "height": random.randint(5, 20)},
            package_value=round(random.uniform(10.0, 500.0), 2),
            estimated_distance=round(distance_km, 1),
            estimated_duration=int(distance_km * random.uniform(2, 4)),  # 2-4 minutes per km
            priority=random.choice(list(DeliveryPriority)),
            pickup_floor=random.randint(0, 10),
            delivery_floor=random.randint(0, 15),
            has_elevator_pickup=random.choice([True, False]),
            has_elevator_delivery=random.choice([True, False]),
            customer_name=random.choice(customer_names),
            customer_phone=f"+123456789{random.randint(10, 99)}",
            special_instructions=random.choice([
                None, 
                "Ring doorbell twice", 
                "Leave at front desk", 
                "Call upon arrival",
                "Fragile - handle with care"
            ])
        )
        
        created_delivery = crud.delivery.create(db, obj_in=delivery)
        deliveries.append(created_delivery)
        print(f"Created delivery {i+1}: {pickup['addr']} -> {delivery_loc['addr']}")
    
    return deliveries

def main():
    """Main seeding function"""
    print("Starting database seeding...")
    
    db = SessionLocal()
    try:
        # Check if admin already exists
        existing_admin = crud.user.get_by_email(db, email="admin@omnifair.com")
        if existing_admin:
            print("Admin user already exists, skipping user creation...")
        else:
            print("Creating users and drivers...")
            drivers = create_test_users_and_drivers(db)
        
        print("Creating test deliveries...")
        deliveries = create_test_deliveries(db)
        
        print(f"Database seeding completed successfully!")
        print(f"- Created {len(deliveries)} deliveries")
        
    except Exception as e:
        print(f"Error during seeding: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()