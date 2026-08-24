"""Digital Audits endpoints"""

from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from app.database.session import get_db
from app.schemas.digital_audit import DigitalAuditResponse, DigitalAuditListResponse, RunAuditRequest, RunAuditResponse
from app.schemas.common import PaginatedResponse
from app.services.digital_audit_service import DigitalAuditService
from app.services.opportunity_detector_service import OpportunityDetectorService
from app.api.deps import get_current_active_user, get_client_ip, get_user_agent
from app.models.user import User
from app.services.audit_service import AuditService
from app.core.constants import AuditAction, ResourceType

router = APIRouter(prefix="/audits", tags=["Digital Audits"])


@router.post("/run", response_model=RunAuditResponse)
def run_audit(
    request: Request,
    audit_request: RunAuditRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Run a digital audit for a company"""
    service = DigitalAuditService(db)
    audit = service.run_audit(
        company_id=audit_request.company_id,
        provider_names=audit_request.providers
    )
    
    try:
        opportunity_service = OpportunityDetectorService(db)
        opportunity_service.detect_opportunities(audit.id)
    except Exception as e:
        pass
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.AUDIT_RUN,
        resource=ResourceType.DIGITAL_AUDIT, resource_id=audit.audit_id,
        details={"company_id": audit_request.company_id, "status": audit.status, "score": audit.overall_score},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return RunAuditResponse(
        audit_id=audit.audit_id, status=audit.status,
        message=f"Audit completed with score {audit.overall_score}/100"
    )


@router.get("", response_model=PaginatedResponse[DigitalAuditListResponse])
def list_audits(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    company_id: Optional[int] = None,
    status: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List all audits"""
    service = DigitalAuditService(db)
    items, total = service.list_audits(
        page=page, per_page=per_page, company_id=company_id, status=status
    )
    pages = (total + per_page - 1) // per_page if per_page > 0 else 0
    return PaginatedResponse(
        items=items, total=total, page=page, per_page=per_page, pages=pages
    )


@router.get("/{audit_id}", response_model=DigitalAuditResponse)
def get_audit(
    audit_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get audit by ID with all findings"""
    service = DigitalAuditService(db)
    return service.get_audit(audit_id)


@router.get("/providers")
def list_audit_providers(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List available audit providers"""
    from app.providers.audit.registry import AuditProviderRegistry
    return AuditProviderRegistry.list_providers()
