"""Service schemas"""

from pydantic import BaseModel, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime


class ServiceBase(BaseModel):
    code: str
    name: str
    name_ar: Optional[str] = None
    description: Optional[str] = None
    category: str
    target_industries: Optional[List[str]] = []
    target_countries: Optional[List[str]] = []
    problems_solved: Optional[List[str]] = []
    features: Optional[List[str]] = []
    base_price: float
    minimum_price: float
    maximum_price: float
    monthly_price: Optional[float] = None
    currency: str = "USD"
    implementation_days: int = 14
    complexity: str = "medium"
    
    @field_validator('code')
    @classmethod
    def validate_code(cls, v):
        v = v.strip().lower().replace(' ', '_')
        if len(v) < 2:
            raise ValueError('Service code must be at least 2 characters')
        return v
    
    @field_validator('category')
    @classmethod
    def validate_category(cls, v):
        allowed = ['marketing', 'sales', 'operations', 'customer_service', 'analytics', 'automation', 'content', 'finance']
        if v not in allowed:
            raise ValueError(f'Category must be one of: {", ".join(allowed)}')
        return v
    
    @field_validator('complexity')
    @classmethod
    def validate_complexity(cls, v):
        allowed = ['low', 'medium', 'high']
        if v not in allowed:
            raise ValueError(f'Complexity must be one of: {", ".join(allowed)}')
        return v


class ServiceCreate(ServiceBase):
    pass


class ServiceUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    base_price: Optional[float] = None
    minimum_price: Optional[float] = None
    maximum_price: Optional[float] = None
    monthly_price: Optional[float] = None
    is_active: Optional[bool] = None


class ServiceResponse(BaseModel):
    id: int
    service_id: str
    code: str
    name: str
    name_ar: Optional[str] = None
    description: Optional[str] = None
    category: str
    target_industries: List[str] = []
    target_countries: List[str] = []
    features: List[str] = []
    base_price: float
    minimum_price: float
    maximum_price: float
    monthly_price: Optional[float] = None
    currency: str
    implementation_days: int
    complexity: str
    is_active: bool
    priority: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ServiceListResponse(BaseModel):
    id: int
    service_id: str
    code: str
    name: str
    category: str
    base_price: float
    monthly_price: Optional[float] = None
    complexity: str
    is_active: bool
    
    class Config:
        from_attributes = True
