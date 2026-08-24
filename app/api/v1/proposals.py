"""Proposals endpoints"""

from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database.session import get_db
from app.schemas.proposal import (
    ProposalCreate, ProposalResponse, ProposalListResponse, PublicProposalResponse
)
from app.schemas.common import PaginatedResponse
from app.services.proposal_generator_service import ProposalGeneratorService
from app.api.deps import get_current_active_user, get_client_ip, get_user_agent
from app.models.user import User
from app.services.audit_service import AuditService
from app.core.constants import AuditAction, ResourceType

router = APIRouter(prefix="/proposals", tags=["Proposals"])


@router.get("/stats")
def get_proposal_stats(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get proposal statistics"""
    service = ProposalGeneratorService(db)
    return service.get_stats()


@router.get("", response_model=PaginatedResponse[ProposalListResponse])
def list_proposals(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    lead_id: Optional[int] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List all proposals"""
    service = ProposalGeneratorService(db)
    items, total = service.list_proposals(
        page=page, per_page=per_page, status=status, lead_id=lead_id
    )
    pages = (total + per_page - 1) // per_page if per_page > 0 else 0
    return PaginatedResponse(
        items=items, total=total, page=page, per_page=per_page, pages=pages
    )


@router.get("/{proposal_id}", response_model=ProposalResponse)
def get_proposal(
    proposal_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get proposal by ID"""
    service = ProposalGeneratorService(db)
    return service.get_proposal(proposal_id)


@router.post("", response_model=ProposalResponse, status_code=201)
def create_proposal(
    request: Request,
    proposal_data: ProposalCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new proposal"""
    service = ProposalGeneratorService(db)
    proposal = service.generate_proposal(
        lead_id=proposal_data.lead_id, company_id=proposal_data.company_id,
        service_id=proposal_data.service_id, title=proposal_data.title,
        executive_summary=proposal_data.executive_summary,
        problem_statement=proposal_data.problem_statement,
        evidence_section=proposal_data.evidence_section,
        solution_section=proposal_data.solution_section,
        features_section=proposal_data.features_section,
        benefits_section=proposal_data.benefits_section,
        implementation_plan=proposal_data.implementation_plan,
        timeline_section=proposal_data.timeline_section,
        terms_section=proposal_data.terms_section,
        setup_price=proposal_data.setup_price,
        monthly_price=proposal_data.monthly_price,
        currency=proposal_data.currency,
        valid_days=proposal_data.valid_days,
        contact_name=proposal_data.contact_name,
        contact_email=proposal_data.contact_email,
        contact_phone=proposal_data.contact_phone,
        created_by_id=current_user.id
    )
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.PROPOSAL_CREATE,
        resource=ResourceType.PROPOSAL, resource_id=proposal.proposal_number,
        details={"title": proposal.title},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return proposal


@router.post("/{proposal_id}/send", response_model=ProposalResponse)
def send_proposal(
    proposal_id: int,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Mark proposal as sent"""
    service = ProposalGeneratorService(db)
    proposal = service.send_proposal(proposal_id)
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.PROPOSAL_SEND,
        resource=ResourceType.PROPOSAL, resource_id=proposal.proposal_number,
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return proposal


@router.post("/{proposal_id}/accept", response_model=ProposalResponse)
def accept_proposal(
    proposal_id: int,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Mark proposal as accepted"""
    service = ProposalGeneratorService(db)
    proposal = service.accept_proposal(proposal_id)
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.PROPOSAL_ACCEPT,
        resource=ResourceType.PROPOSAL, resource_id=proposal.proposal_number,
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return proposal


@router.get("/public/{proposal_token}", response_model=PublicProposalResponse)
def get_public_proposal(
    proposal_token: str,
    request: Request,
    db: Session = Depends(get_db)
):
    """Get public proposal (no authentication required)"""
    service = ProposalGeneratorService(db)
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=None, action=AuditAction.PROPOSAL_VIEW,
        resource=ResourceType.PROPOSAL, resource_id=proposal_token,
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return service.get_public_proposal(proposal_token)
