"""Company Intelligence endpoints"""

from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database.session import get_db
from app.schemas.company_intelligence import CompanyIntelligenceResponse
from app.schemas.common import PaginatedResponse
from app.services.company_intelligence_service import CompanyIntelligenceService
from app.api.deps import get_current_active_user, get_client_ip, get_user_agent
from app.models.user import User
from app.services.audit_service import AuditService
from app.core.constants import AuditAction, ResourceType

router = APIRouter(prefix="/intelligence", tags=["Company Intelligence"])


@router.get("/company/{company_id}", response_model=CompanyIntelligenceResponse)
def get_company_intelligence(
    company_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get latest intelligence for a company"""
    service = CompanyIntelligenceService(db)
    intelligence = service.get_latest_intelligence(company_id)
    if not intelligence:
        intelligence = service.build_intelligence(company_id)
    return intelligence


@router.post("/company/{company_id}/build", response_model=CompanyIntelligenceResponse)
def build_company_intelligence(
    company_id: int,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Build/refresh intelligence for a company"""
    service = CompanyIntelligenceService(db)
    intelligence = service.build_intelligence(company_id)
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.INTELLIGENCE_CREATE,
        resource=ResourceType.INTELLIGENCE, resource_id=str(intelligence.id),
        details={"company_id": company_id},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return intelligence
