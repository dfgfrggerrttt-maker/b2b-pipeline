"""Role schemas"""

from pydantic import BaseModel, field_validator
from typing import Optional, List
from datetime import datetime


class RoleCreate(BaseModel):
    name: str
    display_name: Optional[str] = None
    description: Optional[str] = None
    permissions: List[str] = []
    
    @field_validator('name')
    @classmethod
    def validate_name(cls, v):
        v = v.strip().lower()
        if len(v) < 2:
            raise ValueError('Role name must be at least 2 characters')
        return v


class RoleUpdate(BaseModel):
    display_name: Optional[str] = None
    description: Optional[str] = None
    permissions: Optional[List[str]] = None
    is_active: Optional[bool] = None


class RoleResponse(BaseModel):
    id: int
    name: str
    display_name: Optional[str] = None
    description: Optional[str] = None
    permissions: List[str] = []
    is_system: bool
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
