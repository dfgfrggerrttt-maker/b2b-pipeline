"""Compliance endpoints"""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from typing import Optional

from app.database.session import get_db
from app.schemas.compliance import (
    SuppressionCreate, SuppressionResponse,
    ConsentCreate, ConsentResponse,
    ComplianceCheckRequest, ComplianceCheckResponse
)
from app.services.compliance_service import ComplianceService
from app.api.deps import get_current_active_user, get_current_superuser, get_client_ip, get_user_agent
from app.models.user import User
from app.services.audit_service import AuditService
from app.core.constants import AuditAction, ResourceType

router = APIRouter(prefix="/compliance", tags=["Compliance"])


@router.post("/check", response_model=ComplianceCheckResponse)
def check_compliance(
    check_data: ComplianceCheckRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Check if contact is allowed for outreach"""
    service = ComplianceService(db)
    return service.check_compliance(
        contact_value=check_data.contact_value,
        channel=check_data.channel,
        company_id=check_data.company_id
    )


@router.post("/suppression", response_model=SuppressionResponse, status_code=201)
def add_to_suppression(
    request: Request,
    suppression_data: SuppressionCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Add contact to suppression list"""
    service = ComplianceService(db)
    entry = service.add_to_suppression(
        contact_value=suppression_data.contact_value,
        contact_type=suppression_data.contact_type,
        channel=suppression_data.channel,
        reason=suppression_data.reason,
        details=suppression_data.details,
        company_id=suppression_data.company_id,
        lead_id=suppression_data.lead_id,
        added_by_id=current_user.id,
        is_permanent=suppression_data.is_permanent,
        expires_at=suppression_data.expires_at
    )
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.SUPPRESSION_ADD,
        resource=ResourceType.SUPPRESSION, resource_id=str(entry.id),
        details={"contact": entry.contact_value, "reason": entry.reason},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return entry


@router.delete("/suppression/{entry_id}")
def remove_from_suppression(
    entry_id: int,
    request: Request,
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db)
):
    """Remove contact from suppression list"""
    service = ComplianceService(db)
    success = service.remove_from_suppression(entry_id)
    
    if success:
        audit_service = AuditService(db)
        audit_service.log_action(
            user_id=current_user.id, action=AuditAction.SUPPRESSION_REMOVE,
            resource=ResourceType.SUPPRESSION, resource_id=str(entry_id),
            ip_address=get_client_ip(request),
            user_agent=get_user_agent(request)
        )
    
    return {"success": success}


@router.post("/consent", response_model=ConsentResponse, status_code=201)
def record_consent(
    request: Request,
    consent_data: ConsentCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Record consent for outreach"""
    service = ComplianceService(db)
    consent = service.record_consent(
        company_id=consent_data.company_id,
        contact_value=consent_data.contact_value,
        contact_type=consent_data.contact_type,
        channel=consent_data.channel,
        consent_type=consent_data.consent_type,
        consent_date=consent_data.consent_date,
        legal_basis_description=consent_data.legal_basis_description,
        evidence_url=consent_data.evidence_url,
        evidence_notes=consent_data.evidence_notes
    )
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.CONSENT_CREATE,
        resource=ResourceType.CONSENT, resource_id=str(consent.id),
        details={"company_id": consent.company_id, "channel": consent.channel},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return consent


@router.post("/consent/{consent_id}/withdraw", response_model=ConsentResponse)
def withdraw_consent(
    consent_id: int,
    request: Request,
    reason: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Withdraw consent"""
    service = ComplianceService(db)
    success = service.withdraw_consent(consent_id, reason)
    
    if success:
        audit_service = AuditService(db)
        audit_service.log_action(
            user_id=current_user.id, action=AuditAction.CONSENT_WITHDRAW,
            resource=ResourceType.CONSENT, resource_id=str(consent_id),
            details={"reason": reason},
            ip_address=get_client_ip(request),
            user_agent=get_user_agent(request)
        )
    
    from app.models.consent import ConsentRecord
    consent = db.query(ConsentRecord).filter(ConsentRecord.id == consent_id).first()
    if not consent:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("ConsentRecord", str(consent_id))
    return consent
