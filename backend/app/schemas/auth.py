"""
Authentication schemas
"""

from pydantic import BaseModel, EmailStr
from typing import Optional
from app.models.user import UserRole

class Token(BaseModel):
    access_token: str
    token_type: str
    expires_in: int

class UserCreate(BaseModel):
    email: EmailStr
    username: str
    password: str
    full_name: Optional[str] = None
    role: Optional[UserRole] = UserRole.DRIVER

class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    full_name: Optional[str]
    role: UserRole
    is_active: bool

    class Config:
        from_attributes = True
    
    @classmethod
    def from_dict(cls, data: dict):
        """Create UserResponse from dictionary (Supabase data)"""
        # Convert string role to enum
        role_str = data.get('role', 'driver')
        try:
            role = UserRole(role_str)
        except:
            role = UserRole.DRIVER
        
        return cls(
            id=data['id'],
            email=data.get('email', ''),
            username=data.get('username', data.get('email', '')),
            full_name=data.get('full_name'),
            role=role,
            is_active=data.get('is_active', True)
        )