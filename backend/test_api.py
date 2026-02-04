"""
Quick test script to verify backend API endpoints are working
"""

import requests
import json
from typing import Optional

BASE_URL = "http://localhost:8000/api/v1"

def test_health():
    """Test health check endpoint"""
    print("Testing health check...")
    try:
        response = requests.get("http://localhost:8000/health")
        print(f"✅ Health check: {response.status_code}")
        print(f"   Response: {json.dumps(response.json(), indent=2)}")
        return True
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_auth():
    """Test authentication"""
    print("\nTesting authentication...")
    try:
        # Try to register a test user
        register_data = {
            "email": "test@omnifair.ai",
            "username": "testuser",
            "password": "testpass123",
            "full_name": "Test User",
            "role": "dispatcher"
        }
        
        response = requests.post(f"{BASE_URL}/auth/register", json=register_data)
        if response.status_code in [200, 201, 400]:  # 400 if user exists
            print(f"✅ Registration endpoint: {response.status_code}")
        else:
            print(f"⚠️  Registration: {response.status_code}")
        
        # Try to login
        login_data = {
            "username": "testuser",
            "password": "testpass123"
        }
        
        response = requests.post(
            f"{BASE_URL}/auth/login",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        if response.status_code == 200:
            token = response.json().get("access_token")
            print(f"✅ Login successful")
            return token
        else:
            print(f"❌ Login failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Auth test failed: {e}")
        return None

def test_deliveries(token: Optional[str] = None):
    """Test delivery endpoints"""
    print("\nTesting delivery endpoints...")
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    
    try:
        # List deliveries
        response = requests.get(f"{BASE_URL}/deliveries", headers=headers)
        print(f"✅ List deliveries: {response.status_code}")
        
        # Get dashboard metrics
        response = requests.get(f"{BASE_URL}/analytics/dashboard", headers=headers)
        if response.status_code == 200:
            print(f"✅ Dashboard metrics: {response.status_code}")
            data = response.json()
            print(f"   Active deliveries: {data.get('delivery_metrics', {}).get('active', 0)}")
            print(f"   Available drivers: {data.get('driver_metrics', {}).get('available', 0)}")
        else:
            print(f"⚠️  Dashboard: {response.status_code}")
        
        return True
    except Exception as e:
        print(f"❌ Delivery test failed: {e}")
        return False

def test_drivers(token: Optional[str] = None):
    """Test driver endpoints"""
    print("\nTesting driver endpoints...")
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    
    try:
        response = requests.get(f"{BASE_URL}/drivers", headers=headers)
        print(f"✅ List drivers: {response.status_code}")
        return True
    except Exception as e:
        print(f"❌ Driver test failed: {e}")
        return False

def main():
    print("=" * 60)
    print("OmniFair AI Backend API Test")
    print("=" * 60)
    
    # Test health
    if not test_health():
        print("\n❌ Backend is not running or health check failed")
        print("   Make sure the backend is running: cd backend && uvicorn app.main:app --reload")
        return
    
    # Test auth
    token = test_auth()
    
    # Test endpoints
    test_deliveries(token)
    test_drivers(token)
    
    print("\n" + "=" * 60)
    print("Test completed!")
    print("=" * 60)

if __name__ == "__main__":
    main()

