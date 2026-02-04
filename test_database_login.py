#!/usr/bin/env python
"""
Test script to verify database initialization and login functionality
"""

import os
import sys
import asyncio
from pathlib import Path

# Add the app directory to Python path
app_dir = Path(__file__).parent / "app"
if str(app_dir) not in sys.path:
    sys.path.insert(0, str(Path(__file__).parent))

# Load environment variables from backend/.env (has the actual Supabase creds)
from dotenv import load_dotenv
backend_env = Path(__file__).parent / "backend" / ".env"
if backend_env.exists():
    load_dotenv(backend_env)
else:
    # Fallback to root .env
    root_env = Path(__file__).parent / ".env"
    load_dotenv(root_env)

def test_supabase_connection():
    """Test Supabase connection"""
    print("=" * 60)
    print("Testing Supabase Connection...")
    print("=" * 60)
    
    try:
        from app.db.supabase_client import SupabaseClient
        supabase = SupabaseClient()
        print("✓ Supabase client created successfully")
        print(f"  URL: {supabase.supabase_url}")
        
        # Test basic query
        response = supabase.client.table("user").select("COUNT(*)").execute()
        print(f"✓ Database connection verified")
        return True
    except Exception as e:
        print(f"✗ Supabase connection failed: {e}")
        return False

def test_auth_service():
    """Test authentication service"""
    print("\n" + "=" * 60)
    print("Testing Authentication Service...")
    print("=" * 60)
    
    try:
        from app.services.auth_service import auth_service
        
        # Test creating a test user
        test_email = "test@omnifair.ai"
        test_password = "testpass123"
        
        print(f"Testing user creation with email: {test_email}")
        
        # Try to create user
        user = auth_service.create_user(
            email=test_email,
            password=test_password,
            role="driver",
            is_superuser=False
        )
        
        if user:
            print(f"✓ User created successfully: ID {user.get('id')}")
            
            # Test authentication
            print(f"Testing authentication...")
            authenticated_user = auth_service.authenticate_user(test_email, test_password)
            
            if authenticated_user:
                print(f"✓ Authentication successful")
                return True
            else:
                print(f"✗ Authentication failed")
                return False
        else:
            print(f"✗ User creation failed (user may already exist)")
            return False
            
    except Exception as e:
        print(f"✗ Authentication service test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_database_init():
    """Test database initialization"""
    print("\n" + "=" * 60)
    print("Testing Database Initialization...")
    print("=" * 60)
    
    try:
        from app.db.init_db import init_db
        
        print("Running database initialization...")
        init_db()
        print("✓ Database initialization completed")
        return True
        
    except Exception as e:
        print(f"✗ Database initialization failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_login_endpoint():
    """Test login endpoint"""
    print("\n" + "=" * 60)
    print("Testing Login Endpoint...")
    print("=" * 60)
    
    try:
        from app.services.auth_service import auth_service
        from app.core import security
        from datetime import timedelta
        from app.core.config import settings
        
        # Use admin credentials from config
        admin_email = settings.FIRST_SUPERUSER
        admin_password = settings.FIRST_SUPERUSER_PASSWORD
        
        print(f"Testing login with: {admin_email}")
        
        # Authenticate
        user = auth_service.authenticate_user(admin_email, admin_password)
        
        if user:
            print(f"✓ Admin user authenticated: ID {user.get('id')}")
            
            # Generate token
            access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
            token = security.create_access_token(
                user.get("id"), expires_delta=access_token_expires
            )
            
            print(f"✓ JWT token generated successfully")
            print(f"  Token (first 50 chars): {token[:50]}...")
            return True
        else:
            print(f"✗ Authentication failed for admin user")
            print(f"  This is expected if admin user wasn't created yet")
            return False
            
    except Exception as e:
        print(f"✗ Login endpoint test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests"""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 15 + "OmniFair AI - System Test Suite" + " " * 12 + "║")
    print("╚" + "=" * 58 + "╝")
    
    results = {
        "Supabase Connection": test_supabase_connection(),
        "Database Initialization": test_database_init(),
        "Authentication Service": test_auth_service(),
        "Login Endpoint": test_login_endpoint(),
    }
    
    print("\n" + "=" * 60)
    print("Test Results Summary")
    print("=" * 60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✓ PASSED" if result else "✗ FAILED"
        print(f"{test_name:<40} {status}")
    
    print("=" * 60)
    print(f"Total: {passed}/{total} tests passed")
    print("=" * 60)
    
    return 0 if passed == total else 1

if __name__ == "__main__":
    sys.exit(main())
