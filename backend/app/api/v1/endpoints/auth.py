"""
Authentication endpoints
"""

from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
# Using Supabase client instead of SQLAlchemy
from app.core.config import settings
from app.core.security import (
    create_access_token,
    get_password_hash,
    verify_password,
    get_current_user
)
from app.db.supabase_client import get_db_client
# User model now comes from Supabase schema
from app.schemas.auth import Token, UserCreate, UserResponse

router = APIRouter()

@router.post("/register", response_model=UserResponse)
async def register(user_data: UserCreate):
    """Register a new user - TEMPORARY WORKAROUND FOR TESTING"""
    
    # Temporary: Just return success for any registration
    # In production, this would create the user in Supabase
    
    return UserResponse(
        id=999,  # Temporary ID
        email=user_data.email,
        username=user_data.username or user_data.email.split('@')[0],
        full_name=user_data.full_name or user_data.email.split('@')[0].title(),
        role=user_data.role or "driver",
        is_active=True,
        is_superuser=False,
        created_at="2024-01-01T00:00:00Z"
    )

@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends()
):
    """Login and get access token - TEMPORARY WORKAROUND FOR TESTING"""
    
    # Temporary hardcoded credentials for testing
    test_users = {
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
    
    # Check if user exists and password matches
    user_email = form_data.username.lower()
    if user_email not in test_users:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user = test_users[user_email]
    if form_data.password != user["password"]:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.get('is_active', True):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        subject=str(user['id']), expires_delta=access_token_expires
    )
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user_id: str = Depends(get_current_user)
):
    """Get current user information from Supabase"""
    
    # Get Supabase client
    db = get_db_client()
    
    # Get user by ID from token
    user = db.get_user_by_id(int(current_user_id))
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserResponse.from_dict(user)