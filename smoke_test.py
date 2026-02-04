"""Comprehensive smoke tests for OmniFair AI"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("\n1. Testing /health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/health", timeout=5)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print(f"   Response: {response.json()}")
            print("   [OK] Health check passed")
            return True
        else:
            print(f"   [WARN] Unexpected status: {response.status_code}")
            return False
    except Exception as e:
        print(f"   [FAIL] Error: {e}")
        return False

def test_docs():
    """Test API documentation"""
    print("\n2. Testing /docs endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/docs", timeout=5)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print("   [OK] API docs accessible")
            return True
        else:
            print(f"   [FAIL] Status: {response.status_code}")
            return False
    except Exception as e:
        print(f"   [FAIL] Error: {e}")
        return False

def test_openapi():
    """Test OpenAPI schema"""
    print("\n3. Testing /openapi.json endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/openapi.json", timeout=5)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            schema = response.json()
            print(f"   API Title: {schema.get('info', {}).get('title')}")
            print(f"   Endpoints: {len(schema.get('paths', {}))}")
            print("   [OK] OpenAPI schema valid")
            return True
        else:
            print(f"   [FAIL] Status: {response.status_code}")
            return False
    except Exception as e:
        print(f"   [FAIL] Error: {e}")
        return False

def test_drivers_list():
    """Test drivers endpoint"""
    print("\n4. Testing /api/v1/drivers endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/drivers", timeout=5)
        print(f"   Status: {response.status_code}")
        if response.status_code in [200, 401]:  # OK or Unauthorized
            if response.status_code == 200:
                data = response.json()
                print(f"   Drivers count: {len(data) if isinstance(data, list) else 'N/A'}")
                print("   [OK] Drivers endpoint accessible")
            else:
                print("   [OK] Endpoint exists (auth required)")
            return True
        else:
            print(f"   [WARN] Status: {response.status_code}")
            return False
    except Exception as e:
        print(f"   [FAIL] Error: {e}")
        return False

def test_deliveries_list():
    """Test deliveries endpoint"""
    print("\n5. Testing /api/v1/deliveries endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/deliveries", timeout=5)
        print(f"   Status: {response.status_code}")
        if response.status_code in [200, 401]:  # OK or Unauthorized
            if response.status_code == 200:
                data = response.json()
                print(f"   Deliveries count: {len(data) if isinstance(data, list) else 'N/A'}")
                print("   [OK] Deliveries endpoint accessible")
            else:
                print("   [OK] Endpoint exists (auth required)")
            return True
        else:
            print(f"   [WARN] Status: {response.status_code}")
            return False
    except Exception as e:
        print(f"   [FAIL] Error: {e}")
        return False

def test_frontend():
    """Test frontend"""
    print("\n6. Testing frontend at http://localhost:3000...")
    try:
        response = requests.get("http://localhost:3000", timeout=5)
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print("   [OK] Frontend is serving")
            return True
        else:
            print(f"   [FAIL] Status: {response.status_code}")
            return False
    except Exception as e:
        print(f"   [FAIL] Error: {e}")
        return False

def main():
    print("="*60)
    print("OmniFair AI - Smoke Tests")
    print("="*60)
    
    results = []
    results.append(("Health Check", test_health()))
    results.append(("API Docs", test_docs()))
    results.append(("OpenAPI Schema", test_openapi()))
    results.append(("Drivers Endpoint", test_drivers_list()))
    results.append(("Deliveries Endpoint", test_deliveries_list()))
    results.append(("Frontend", test_frontend()))
    
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "[PASS]" if result else "[FAIL]"
        print(f"  {status} {name}")
    
    print(f"\nPassed: {passed}/{total}")
    
    if passed == total:
        print("\n[SUCCESS] All smoke tests passed!")
    elif passed >= total * 0.7:
        print("\n[PARTIAL] Most tests passed, system is functional")
    else:
        print("\n[WARNING] Several tests failed")
    
    return passed == total

if __name__ == "__main__":
    try:
        success = main()
        exit(0 if success else 1)
    except Exception as e:
        print(f"\nFATAL ERROR: {e}")
        exit(1)
