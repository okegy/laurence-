from typing import Optional, Dict, Any, Generator
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt
from pydantic import ValidationError

from app import schemas
from app.core import security
from app.core.config import settings
from app.services.auth_service import auth_service
from app.db.session import SessionLocal

security_scheme = HTTPBearer()

def get_db() -> Generator:
    try:
        db = SessionLocal()
        yield db
    finally:
        db.close()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security_scheme)
) -> Dict[str, Any]:
    # BYPASS AUTHENTICATION FOR DEMO
    return {
        "id": 1,
        "email": "admin@omnifair.com",
        "hashed_password": "mock_hash",
        "is_active": True,
        "is_superuser": True,
        "role": "admin"
    }

def get_current_active_user(
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """
    Check if current user is active
    """
    if not auth_service.is_active(current_user):
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

def get_current_active_superuser(
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """
    Check if current user is a superuser
    """
    if not auth_service.is_superuser(current_user):
        raise HTTPException(
            status_code=400, detail="The user doesn't have enough privileges"
        )
    return current_user

def get_current_driver(
    current_user: Dict[str, Any] = Depends(get_current_active_user)
) -> Dict[str, Any]:
    """
    Get current driver user
    """
    if current_user.get("role") not in ["driver", "admin"]:
        raise HTTPException(status_code=400, detail="User is not a driver")
    return current_user

def get_current_admin_or_dispatcher(
    current_user: Dict[str, Any] = Depends(get_current_active_user)
) -> Dict[str, Any]:
    # Check role from dict
    role = current_user.get("role")
    if role not in ["admin", "dispatcher"]:
        raise HTTPException(
            status_code=400, detail="Insufficient privileges"
        )
    return current_user