"""User schemas"""

from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


class RoleInfo(BaseModel):
    id: int
    name: str
    display_name: Optional[str] = None
    
    class Config:
        from_attributes = True


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    role_ids: Optional[List[int]] = []


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    is_active: Optional[bool] = None
    role_ids: Optional[List[int]] = None


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    is_active: bool
    is_superuser: bool
    roles: List[RoleInfo] = []
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ResetPasswordRequest(BaseModel):
    new_password: str
