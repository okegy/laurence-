from typing import Any, List, Dict, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app import schemas
from app.api import deps
from app.services.auth_service import auth_service
from app.db.supabase_client import SupabaseClient

router = APIRouter()

@router.get("/", response_model=List[schemas.User])
def read_users(
    skip: int = 0,
    limit: int = 100,
    current_user: Dict[str, Any] = Depends(deps.get_current_active_superuser),
) -> Any:
    """
    Retrieve users (requires superuser role).
    """
    try:
        supabase = SupabaseClient()
        # Note: Supabase select doesn't support native OFFSET/LIMIT the same way
        # This is a simplified version - for production, use proper pagination
        response = supabase.client.table("user").select("id,email,is_active,is_superuser,role").execute()
        users_data = response.data[skip:skip+limit] if response.data else []
        return [schemas.User(**user) for user in users_data]
    except Exception as e:
        print(f"Error reading users: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve users")

@router.post("/", response_model=schemas.User)
def create_user(
    *,
    user_in: schemas.UserCreate,
    current_user: Dict[str, Any] = Depends(deps.get_current_active_superuser),
) -> Any:
    """
    Create new user (requires superuser role).
    """
    # Check if user already exists
    existing_user = auth_service.get_user_by_email(user_in.email)
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="The user with this email already exists in the system.",
        )
    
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

@router.get("/me", response_model=schemas.User)
def read_user_me(
    current_user: Dict[str, Any] = Depends(deps.get_current_active_user),
) -> Any:
    """
    Get current user.
    """
    return schemas.User(
        id=current_user.get("id"),
        email=current_user.get("email"),
        is_active=current_user.get("is_active", True),
        is_superuser=current_user.get("is_superuser", False),
        role=current_user.get("role", "driver")
    )

@router.put("/me", response_model=schemas.User)
def update_user_me(
    *,
    password: Optional[str] = None,
    email: Optional[str] = None,
    current_user: Dict[str, Any] = Depends(deps.get_current_active_user),
) -> Any:
    """
    Update own user information.
    """
    update_data = {}
    if password is not None:
        update_data["password"] = password
    if email is not None:
        update_data["email"] = email
    
    if update_data:
        success = auth_service.update_user(current_user.get("id"), **update_data)
        if not success:
            raise HTTPException(status_code=400, detail="Failed to update user")
    
    # Fetch updated user
    updated_user = auth_service.get_user_by_id(current_user.get("id"))
    if not updated_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return schemas.User(
        id=updated_user.get("id"),
        email=updated_user.get("email"),
        is_active=updated_user.get("is_active", True),
        is_superuser=updated_user.get("is_superuser", False),
        role=updated_user.get("role", "driver")
    )

@router.get("/{user_id}", response_model=schemas.User)
def read_user_by_id(
    user_id: int,
    current_user: Dict[str, Any] = Depends(deps.get_current_active_user),
) -> Any:
    """
    Get a specific user by id.
    """
    user = auth_service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Allow user to read own info or require superuser for others
    if user.get("id") != current_user.get("id") and not auth_service.is_superuser(current_user):
        raise HTTPException(
            status_code=400, detail="The user doesn't have enough privileges"
        )
    
    return schemas.User(
        id=user.get("id"),
        email=user.get("email"),
        is_active=user.get("is_active", True),
        is_superuser=user.get("is_superuser", False),
        role=user.get("role", "driver")
    )