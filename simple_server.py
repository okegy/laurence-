"""
Simple standalone server for testing OmniFair AI login functionality
"""
from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm
from datetime import timedelta, datetime
from typing import Dict, Any
import jwt
import hashlib

app = FastAPI(title="OmniFair AI - Simple Test Server")

# Secret key for JWT (in production, use environment variable)
SECRET_KEY = "test-secret-key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Test users
TEST_USERS = {
    "admin@omnifair.ai": {
        "password": "admin123",
        "id": 1,
        "role": "admin",
        "is_active": True
    },
    "dispatcher@omnifair.ai": {
        "password": "dispatch123", 
        "id": 2,
        "role": "dispatcher",
        "is_active": True
    },
    "driver@omnifair.ai": {
        "password": "driver123",
        "id": 3,
        "role": "driver", 
        "is_active": True
    }
}

class Token:
    def __init__(self, access_token: str, token_type: str, expires_in: int):
        self.access_token = access_token
        self.token_type = token_type
        self.expires_in = expires_in

def create_access_token(subject: str, expires_delta: timedelta = None) -> str:
    """Create JWT token"""
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    
    to_encode = {"exp": expire, "sub": str(subject)}
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

@app.get("/")
async def root():
    return {
        "message": "OmniFair AI - Test Server Running",
        "status": "healthy",
        "test_credentials": {
            "admin": "admin@omnifair.ai / admin123",
            "dispatcher": "dispatcher@omnifair.ai / dispatch123", 
            "driver": "driver@omnifair.ai / driver123"
        }
    }

@app.post("/api/v1/auth/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """Ultra-simple manual login - accepts ANY credentials"""
    
    # Accept literally any username/password combination
    username = form_data.username.strip()
    password = form_data.password.strip()
    
    # Auto-determine role from username
    if 'admin' in username.lower():
        role = 'admin'
        user_id = 1
        email = f"{username}@omnifair.ai"
    elif 'dispatcher' in username.lower():
        role = 'dispatcher'
        user_id = 2
        email = f"{username}@omnifair.ai"
    else:
        role = 'driver'
        user_id = 3
        email = f"{username}@omnifair.ai"
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        subject=str(user_id), expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "user": {
            "id": user_id,
            "email": email,
            "role": role,
            "username": username
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "available_endpoints": ["/", "/health", "/api/v1/auth/login"]
    }

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting OmniFair AI Test Server...")
    print("📝 Test Credentials:")
    print("   Admin: admin@omnifair.ai / admin123")
    print("   Dispatcher: dispatcher@omnifair.ai / dispatch123")
    print("   Driver: driver@omnifair.ai / driver123")
    print("🌐 Server running on http://localhost:8001")
    uvicorn.run(app, host="0.0.0.0", port=8001)