"""Opportunity schemas"""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class OpportunityResponse(BaseModel):
    id: int
    opportunity_id: str
    company_id: int
    audit_id: Optional[int] = None
    title: str
    problem: str
    evidence: Optional[str] = None
    severity: str
    confidence: str
    business_impact: Optional[str] = None
    priority: int
    recommended_service_code: Optional[str] = None
    recommended_service_name: Optional[str] = None
    solution_description: Optional[str] = None
    estimated_roi_percentage: Optional[float] = None
    estimated_monthly_saving: Optional[float] = None
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class OpportunityListResponse(BaseModel):
    id: int
    opportunity_id: str
    company_id: int
    title: str
    severity: str
    priority: int
    recommended_service_name: Optional[str] = None
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class OpportunityUpdate(BaseModel):
    status: Optional[str] = None
    notes: Optional[str] = None
    priority: Optional[int] = None
