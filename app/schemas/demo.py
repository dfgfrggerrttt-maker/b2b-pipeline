"""Demo schemas"""

from pydantic import BaseModel, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime

from app.core.constants import DemoTemplateType


class DemoCreate(BaseModel):
    lead_id: Optional[int] = None
    company_id: Optional[int] = None
    service_id: Optional[int] = None
    title: str
    description: Optional[str] = None
    template_type: str = DemoTemplateType.GENERIC
    expires_in_days: int = 30
    
    @field_validator('template_type')
    @classmethod
    def validate_template_type(cls, v):
        allowed = [
            DemoTemplateType.GENERIC, DemoTemplateType.BOOKING,
            DemoTemplateType.WEBSITE, DemoTemplateType.WHATSAPP,
            DemoTemplateType.INVOICE, DemoTemplateType.CRM,
            DemoTemplateType.DASHBOARD,
        ]
        if v not in allowed:
            raise ValueError(f'Template type must be one of: {", ".join(allowed)}')
        return v
    
    @field_validator('expires_in_days')
    @classmethod
    def validate_expires(cls, v):
        if v < 1 or v > 365:
            raise ValueError('Expiration must be between 1 and 365 days')
        return v


class DemoResponse(BaseModel):
    id: int
    demo_token: str
    lead_id: Optional[int] = None
    company_id: Optional[int] = None
    title: str
    template_type: str
    company_name: Optional[str] = None
    recommended_service_name: Optional[str] = None
    estimated_price: Optional[float] = None
    monthly_price: Optional[float] = None
    currency: str
    is_active: bool
    expires_at: datetime
    view_count: int
    cta_click_count: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class DemoListResponse(BaseModel):
    id: int
    demo_token: str
    title: str
    template_type: str
    company_name: Optional[str] = None
    is_active: bool
    is_expired: bool
    expires_at: datetime
    view_count: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class PublicDemoResponse(BaseModel):
    demo_token: str
    title: str
    description: Optional[str] = None
    template_type: str
    company_name: Optional[str] = None
    recommended_service_name: Optional[str] = None
    solution_description: Optional[str] = None
    key_features: List[str] = []
    benefits: List[str] = []
    demo_data: Dict[str, Any] = {}
    estimated_price: Optional[float] = None
    monthly_price: Optional[float] = None
    currency: str
    is_expired: bool
    status: str
