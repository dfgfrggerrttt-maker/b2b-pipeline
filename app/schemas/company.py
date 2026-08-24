"""Company schemas"""

from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List
from datetime import datetime


class CompanyContactCreate(BaseModel):
    contact_type: str
    value: str
    is_primary: bool = False


class CompanyContactResponse(BaseModel):
    id: int
    contact_type: str
    value: str
    is_primary: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class CompanyBase(BaseModel):
    name: str
    country_id: int
    city: str
    address: Optional[str] = None
    industry_id: Optional[int] = None
    website: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    whatsapp: Optional[str] = None
    google_business_url: Optional[str] = None
    rating: Optional[float] = None
    review_count: Optional[int] = 0
    description: Optional[str] = None
    
    @field_validator('name')
    @classmethod
    def validate_name(cls, v):
        v = v.strip()
        if len(v) < 2:
            raise ValueError('Company name must be at least 2 characters')
        return v


class CompanyCreate(CompanyBase):
    source: str = "manual"
    contacts: Optional[List[CompanyContactCreate]] = []


class CompanyUpdate(BaseModel):
    name: Optional[str] = None
    city: Optional[str] = None
    industry_id: Optional[int] = None
    website: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    rating: Optional[float] = None
    is_active: Optional[bool] = None


class CompanyResponse(BaseModel):
    id: int
    company_id: str
    name: str
    country_id: int
    city: str
    industry_id: Optional[int] = None
    website: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    rating: Optional[float] = None
    review_count: int = 0
    is_active: bool
    source: str
    created_at: datetime
    updated_at: datetime
    country_code: Optional[str] = None
    industry_name: Optional[str] = None
    contacts: List[CompanyContactResponse] = []
    
    class Config:
        from_attributes = True


class CompanyListResponse(BaseModel):
    id: int
    company_id: str
    name: str
    city: str
    country_code: Optional[str] = None
    industry_name: Optional[str] = None
    rating: Optional[float] = None
    source: str
    created_at: datetime
    
    class Config:
        from_attributes = True
