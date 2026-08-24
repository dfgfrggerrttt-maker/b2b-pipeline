"""Lead schemas"""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class LeadCreate(BaseModel):
    company_id: int
    opportunity_id: Optional[int] = None
    audit_id: Optional[int] = None
    title: str
    description: Optional[str] = None
    owner_id: Optional[int] = None


class LeadUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    owner_id: Optional[int] = None
    notes: Optional[str] = None
    lost_reason: Optional[str] = None


class LeadResponse(BaseModel):
    id: int
    lead_id: str
    company_id: int
    company_name: Optional[str] = None
    title: str
    status: str
    score_category: Optional[str] = None
    total_score: int
    matched_service_name: Optional[str] = None
    recommended_price: Optional[float] = None
    monthly_price: Optional[float] = None
    owner_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class LeadListResponse(BaseModel):
    id: int
    lead_id: str
    company_id: int
    company_name: Optional[str] = None
    title: str
    status: str
    score_category: Optional[str] = None
    total_score: int
    matched_service_name: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True
