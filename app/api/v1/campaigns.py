"""Campaigns endpoints"""

from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from pydantic import BaseModel

from app.database.session import get_db
from app.schemas.campaign import CampaignCreate, CampaignUpdate, CampaignResponse
from app.schemas.common import PaginatedResponse
from app.services.campaign_service import CampaignService
from app.api.deps import get_current_active_user, get_current_superuser, get_client_ip, get_user_agent
from app.models.user import User
from app.services.audit_service import AuditService
from app.core.constants import AuditAction, ResourceType

router = APIRouter(prefix="/campaigns", tags=["Campaigns"])


class AddLeadsRequest(BaseModel):
    lead_ids: Optional[List[int]] = None
    auto_select: bool = False


@router.get("", response_model=PaginatedResponse[CampaignResponse])
def list_campaigns(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List campaigns"""
    service = CampaignService(db)
    items, total = service.list_campaigns(page=page, per_page=per_page, status=status)
    pages = (total + per_page - 1) // per_page if per_page > 0 else 0
    return PaginatedResponse(
        items=items, total=total, page=page, per_page=per_page, pages=pages
    )


@router.post("", response_model=CampaignResponse, status_code=201)
def create_campaign(
    request: Request,
    campaign_data: CampaignCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new campaign"""
    service = CampaignService(db)
    campaign = service.create_campaign(
        name=campaign_data.name, channel=campaign_data.channel,
        description=campaign_data.description,
        target_score_categories=campaign_data.target_score_categories,
        target_industries=campaign_data.target_industries,
        target_countries=campaign_data.target_countries,
        sequence_id=campaign_data.sequence_id,
        daily_send_limit=campaign_data.daily_send_limit,
        rate_limit_per_hour=campaign_data.rate_limit_per_hour,
        requires_approval=campaign_data.requires_approval,
        owner_id=current_user.id
    )
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.CAMPAIGN_CREATE,
        resource=ResourceType.CAMPAIGN, resource_id=campaign.campaign_id,
        details={"name": campaign.name, "channel": campaign.channel},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return campaign


@router.get("/{campaign_id}", response_model=CampaignResponse)
def get_campaign(
    campaign_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get campaign by ID"""
    service = CampaignService(db)
    return service.get_campaign(campaign_id)


@router.post("/{campaign_id}/activate", response_model=CampaignResponse)
def activate_campaign(
    campaign_id: int,
    request: Request,
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db)
):
    """Activate a campaign"""
    service = CampaignService(db)
    campaign = service.activate_campaign(campaign_id)
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.CAMPAIGN_ACTIVATE,
        resource=ResourceType.CAMPAIGN, resource_id=campaign.campaign_id,
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return campaign


@router.post("/{campaign_id}/add-leads")
def add_leads_to_campaign(
    campaign_id: int,
    request_body: AddLeadsRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Add leads to campaign"""
    service = CampaignService(db)
    count = service.add_leads_to_campaign(
        campaign_id=campaign_id,
        lead_ids=request_body.lead_ids,
        auto_select=request_body.auto_select
    )
    return {"added": count, "campaign_id": campaign_id}
