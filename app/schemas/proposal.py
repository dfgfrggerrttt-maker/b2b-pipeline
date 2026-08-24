"""Proposal schemas"""

from pydantic import BaseModel, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime


class ProposalCreate(BaseModel):
    lead_id: Optional[int] = None
    company_id: Optional[int] = None
    service_id: Optional[int] = None
    title: str
    executive_summary: Optional[str] = None
    problem_statement: Optional[str] = None
    evidence_section: Optional[str] = None
    solution_section: Optional[str] = None
    features_section: Optional[List[str]] = []
    benefits_section: Optional[List[str]] = []
    implementation_plan: Optional[List[Dict[str, Any]]] = []
    timeline_section: Optional[str] = None
    terms_section: Optional[str] = None
    setup_price: Optional[float] = None
    monthly_price: Optional[float] = None
    currency: str = "USD"
    valid_days: int = 30
    contact_name: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    
    @field_validator('valid_days')
    @classmethod
    def validate_valid_days(cls, v):
        if v < 1 or v > 365:
            raise ValueError('Valid days must be between 1 and 365')
        return v


class ProposalResponse(BaseModel):
    id: int
    proposal_token: str
    proposal_number: str
    lead_id: Optional[int] = None
    company_id: Optional[int] = None
    title: str
    setup_price: Optional[float] = None
    monthly_price: Optional[float] = None
    currency: str
    valid_until: Optional[datetime] = None
    status: str
    view_count: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class ProposalListResponse(BaseModel):
    id: int
    proposal_number: str
    title: str
    company_name: Optional[str] = None
    total_amount: Optional[float] = None
    currency: str
    status: str
    view_count: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class PublicProposalResponse(BaseModel):
    proposal_number: str
    title: str
    executive_summary: Optional[str] = None
    problem_statement: Optional[str] = None
    evidence_section: Optional[str] = None
    solution_section: Optional[str] = None
    features_section: List[str] = []
    benefits_section: List[str] = []
    implementation_plan: List[Dict[str, Any]] = []
    timeline_section: Optional[str] = None
    terms_section: Optional[str] = None
    setup_price: Optional[float] = None
    monthly_price: Optional[float] = None
    currency: str
    valid_until: Optional[datetime] = None
    is_expired: bool
    status: str
