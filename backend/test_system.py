"""
Simple system test to verify OmniFair AI is working correctly
"""

import asyncio
import sys
from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from app.services.fairness_engine import FairnessEngine
from app.services.ml_service import MLService
from app.services.external_apis import ExternalAPIService
from app.models.delivery import Delivery, DeliveryStatus, DeliveryPriority
from app.models.driver import Driver

def test_database_connection():
    """Test database connectivity"""
    print("🔍 Testing database connection...")
    try:
        db = SessionLocal()
        result = db.execute("SELECT 1").scalar()
        db.close()
        assert result == 1
        print("✅ Database connection successful")
        return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

def test_fairness_engine():
    """Test fairness engine functionality"""
    print("🔍 Testing fairness engine...")
    try:
        db = SessionLocal()
        fairness_engine = FairnessEngine(db)
        
        # Create a test delivery
        test_delivery = Delivery(
            pickup_address="Test Pickup",
            pickup_lat=40.7128,
            pickup_lng=-74.0060,
            delivery_address="Test Delivery",
            delivery_lat=40.7589,
            delivery_lng=-73.9851,
            package_weight=2.0,
            priority=DeliveryPriority.NORMAL,
            base_distance=3.5
        )
        
        # Test difficulty calculation
        difficulty = fairness_engine.calculate_delivery_difficulty(test_delivery)
        assert 0.3 <= difficulty <= 3.0
        
        db.close()
        print(f"✅ Fairness engine working (difficulty: {difficulty:.2f})")
        return True
    except Exception as e:
        print(f"❌ Fairness engine test failed: {e}")
        return False

def test_ml_service():
    """Test ML service functionality"""
    print("🔍 Testing ML service...")
    try:
        db = SessionLocal()
        ml_service = MLService(db)
        
        # Test model info
        model_info = ml_service.get_model_info()
        assert isinstance(model_info, dict)
        
        db.close()
        print("✅ ML service working")
        return True
    except Exception as e:
        print(f"❌ ML service test failed: {e}")
        return False

async def test_external_apis():
    """Test external API service"""
    print("🔍 Testing external APIs...")
    try:
        external_api = ExternalAPIService()
        
        # Test route info (should work even without API keys)
        route_info = await external_api.get_route_info(
            40.7128, -74.0060,  # NYC coordinates
            40.7589, -73.9851
        )
        
        assert 'distance_miles' in route_info
        assert 'traffic_factor' in route_info
        assert 'weather_factor' in route_info
        
        print(f"✅ External APIs working (distance: {route_info['distance_miles']} mi)")
        return True
    except Exception as e:
        print(f"❌ External APIs test failed: {e}")
        return False

def test_sample_data():
    """Test that sample data exists"""
    print("🔍 Testing sample data...")
    try:
        db = SessionLocal()
        
        # Check for users
        from app.models.user import User
        user_count = db.query(User).count()
        
        # Check for drivers
        driver_count = db.query(Driver).count()
        
        # Check for deliveries
        delivery_count = db.query(Delivery).count()
        
        db.close()
        
        print(f"✅ Sample data loaded: {user_count} users, {driver_count} drivers, {delivery_count} deliveries")
        return True
    except Exception as e:
        print(f"❌ Sample data test failed: {e}")
        return False

async def main():
    """Run all system tests"""
    print("🚀 OmniFair AI System Test")
    print("=" * 50)
    
    tests = [
        ("Database Connection", test_database_connection),
        ("Fairness Engine", test_fairness_engine),
        ("ML Service", test_ml_service),
        ("External APIs", lambda: asyncio.run(test_external_apis())),
        ("Sample Data", test_sample_data),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if await test_func() if asyncio.iscoroutinefunction(test_func) else test_func():
                passed += 1
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
    
    print("=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! OmniFair AI is ready to use.")
        return 0
    else:
        print("⚠️  Some tests failed. Check the logs above.")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)