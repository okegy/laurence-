from datetime import timedelta
from typing import Any
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm

from app import schemas
from app.core import security
from app.core.config import settings
from app.services.auth_service import auth_service

router = APIRouter()

@router.post("/login", response_model=schemas.Token)
def login_access_token(
    form_data: OAuth2PasswordRequestForm = Depends()
) -> Any:
    """
    OAuth2 compatible token login, get an access token for future requests
    """
    # Authenticate user with email and password
    user = auth_service.authenticate_user(
        email=form_data.username, password=form_data.password
    )
    
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    
    if not auth_service.is_active(user):
        raise HTTPException(status_code=400, detail="Inactive user")
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return {
        "access_token": security.create_access_token(
            user.get("id"), expires_delta=access_token_expires
        ),
        "token_type": "bearer",
    }

@router.post("/register", response_model=schemas.User)
def register_user(
    user_in: schemas.UserCreate
) -> Any:
    """
    Register a new user
    """
    # Check if user already exists
    existing_user = auth_service.get_user_by_email(user_in.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    user = auth_service.create_user(
        email=user_in.email,
        password=user_in.password,
        role=user_in.role if hasattr(user_in, 'role') else "driver",
        is_superuser=False
    )
    
    if not user:
        raise HTTPException(status_code=400, detail="Failed to create user")
    
    return schemas.User(
        id=user.get("id"),
        email=user.get("email"),
        is_active=user.get("is_active", True),
        is_superuser=user.get("is_superuser", False),
        role=user.get("role", "driver")
    )

@router.post("/test-token", response_model=schemas.User)
def test_token(
    user_id: int
) -> Any:
    """
    Test access token (simplified version without DB dependency)
    """
    user = auth_service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return schemas.User(
        id=user.get("id"),
        email=user.get("email"),
        is_active=user.get("is_active", True),
        is_superuser=user.get("is_superuser", False),
        role=user.get("role", "driver")
    )