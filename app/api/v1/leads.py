"""Leads endpoints"""

from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database.session import get_db
from app.schemas.lead import LeadCreate, LeadUpdate, LeadResponse, LeadListResponse
from app.schemas.common import PaginatedResponse, SuccessResponse
from app.services.lead_service import LeadService
from app.api.deps import get_current_active_user, get_current_superuser, get_client_ip, get_user_agent
from app.models.user import User
from app.services.audit_service import AuditService
from app.core.constants import AuditAction, ResourceType

router = APIRouter(prefix="/leads", tags=["Leads"])


@router.get("/stats")
def get_lead_stats(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get lead statistics"""
    service = LeadService(db)
    return service.get_stats()


@router.get("", response_model=PaginatedResponse[LeadListResponse])
def list_leads(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    score_category: Optional[str] = None,
    owner_id: Optional[int] = None,
    company_id: Optional[int] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List all leads"""
    service = LeadService(db)
    items, total = service.list_leads(
        page=page, per_page=per_page, status=status,
        score_category=score_category, owner_id=owner_id, company_id=company_id
    )
    pages = (total + per_page - 1) // per_page if per_page > 0 else 0
    return PaginatedResponse(
        items=items, total=total, page=page, per_page=per_page, pages=pages
    )


@router.get("/{lead_id}", response_model=LeadResponse)
def get_lead(
    lead_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get lead by ID"""
    service = LeadService(db)
    return service.get_lead(lead_id)


@router.post("", response_model=LeadResponse, status_code=201)
def create_lead(
    request: Request,
    lead_data: LeadCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new lead"""
    service = LeadService(db)
    lead = service.create_lead(
        company_id=lead_data.company_id, title=lead_data.title,
        opportunity_id=lead_data.opportunity_id, audit_id=lead_data.audit_id,
        description=lead_data.description, owner_id=lead_data.owner_id or current_user.id
    )
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.LEAD_CREATE,
        resource=ResourceType.LEAD, resource_id=lead.lead_id,
        details={"company_id": lead_data.company_id, "title": lead_data.title},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return lead


@router.put("/{lead_id}", response_model=LeadResponse)
def update_lead(
    lead_id: int,
    request: Request,
    lead_data: LeadUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update lead"""
    service = LeadService(db)
    lead = service.update_lead(lead_id, lead_data.model_dump(exclude_unset=True))
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.LEAD_UPDATE,
        resource=ResourceType.LEAD, resource_id=lead.lead_id,
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return lead
