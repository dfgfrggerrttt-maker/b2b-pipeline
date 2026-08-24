"""Digital Audit schemas"""

from pydantic import BaseModel, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime


class AuditFindingResponse(BaseModel):
    id: int
    finding_id: str
    audit_id: int
    category: str
    finding: str
    description: Optional[str] = None
    evidence: Optional[str] = None
    severity: str
    confidence: str
    business_impact: Optional[str] = None
    suggested_solution: Optional[str] = None
    recommended_service_code: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class DigitalAuditResponse(BaseModel):
    id: int
    audit_id: str
    company_id: int
    status: str
    overall_score: int
    total_findings: int
    critical_findings: int
    major_findings: int
    minor_findings: int
    info_findings: int
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    findings: List[AuditFindingResponse] = []
    created_at: datetime
    
    class Config:
        from_attributes = True


class DigitalAuditListResponse(BaseModel):
    id: int
    audit_id: str
    company_id: int
    status: str
    overall_score: int
    total_findings: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class RunAuditRequest(BaseModel):
    company_id: int
    providers: Optional[List[str]] = None


class RunAuditResponse(BaseModel):
    audit_id: str
    status: str
    message: str
