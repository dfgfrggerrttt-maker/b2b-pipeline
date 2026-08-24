"""Compliance schemas"""

from pydantic import BaseModel, field_validator
from typing import Optional, Dict, Any
from datetime import datetime


class SuppressionCreate(BaseModel):
    contact_value: str
    contact_type: str
    channel: str
    reason: str
    details: Optional[str] = None
    company_id: Optional[int] = None
    lead_id: Optional[int] = None
    is_permanent: bool = True
    expires_at: Optional[datetime] = None
    
    @field_validator('contact_type')
    @classmethod
    def validate_contact_type(cls, v):
        allowed = ['email', 'phone']
        if v not in allowed:
            raise ValueError(f'Contact type must be one of: {", ".join(allowed)}')
        return v
    
    @field_validator('channel')
    @classmethod
    def validate_channel(cls, v):
        allowed = ['email', 'whatsapp', 'sms', 'all']
        if v not in allowed:
            raise ValueError(f'Channel must be one of: {", ".join(allowed)}')
        return v
    
    @field_validator('reason')
    @classmethod
    def validate_reason(cls, v):
        allowed = ['opt_out', 'bounced', 'complained', 'invalid', 'spam_report', 'manual', 'legal_request']
        if v not in allowed:
            raise ValueError(f'Reason must be one of: {", ".join(allowed)}')
        return v


class SuppressionResponse(BaseModel):
    id: int
    contact_value: str
    contact_type: str
    channel: str
    reason: str
    details: Optional[str] = None
    company_id: Optional[int] = None
    lead_id: Optional[int] = None
    is_permanent: bool
    expires_at: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class ConsentCreate(BaseModel):
    company_id: int
    contact_value: str
    contact_type: str
    channel: str
    consent_type: str
    consent_date: datetime
    legal_basis_description: Optional[str] = None
    evidence_url: Optional[str] = None
    evidence_notes: Optional[str] = None
    
    @field_validator('consent_type')
    @classmethod
    def validate_consent_type(cls, v):
        allowed = ['legitimate_interest', 'explicit_consent', 'business_relationship', 'public_data', 'inquiry']
        if v not in allowed:
            raise ValueError(f'Consent type must be one of: {", ".join(allowed)}')
        return v


class ConsentResponse(BaseModel):
    id: int
    company_id: int
    contact_value: str
    contact_type: str
    channel: str
    consent_type: str
    consent_given: bool
    consent_date: datetime
    legal_basis_description: Optional[str] = None
    evidence_url: Optional[str] = None
    withdrawn: bool
    withdrawn_at: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class ComplianceCheckRequest(BaseModel):
    contact_value: str
    channel: str
    company_id: Optional[int] = None


class ComplianceCheckResponse(BaseModel):
    is_allowed: bool
    reasons: list
    suppression_entry: Optional[Dict[str, Any]] = None
    consent_record: Optional[Dict[str, Any]] = None
