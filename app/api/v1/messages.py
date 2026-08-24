"""Messages endpoints"""

from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database.session import get_db
from app.schemas.message import MessageCreate, MessageResponse, MessageListResponse, MessageApprovalRequest
from app.schemas.common import PaginatedResponse
from app.services.outreach_service import OutreachService
from app.services.message_generator_service import MessageGeneratorService
from app.api.deps import get_current_active_user, get_client_ip, get_user_agent
from app.models.user import User
from app.services.audit_service import AuditService
from app.core.constants import AuditAction, ResourceType

router = APIRouter(prefix="/messages", tags=["Messages"])


@router.post("/generate")
def generate_message(
    lead_id: int,
    channel: str,
    stage: str = "initial",
    template_id: Optional[int] = None,
    template_code: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Generate a message (preview, not sent)"""
    service = MessageGeneratorService(db)
    return service.generate_message(
        lead_id=lead_id, channel=channel, stage=stage,
        template_id=template_id, template_code=template_code
    )


@router.get("", response_model=PaginatedResponse[MessageListResponse])
def list_messages(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    lead_id: Optional[int] = None,
    campaign_id: Optional[int] = None,
    status: Optional[str] = None,
    channel: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List messages"""
    service = OutreachService(db)
    items, total = service.list_messages(
        page=page, per_page=per_page, lead_id=lead_id,
        campaign_id=campaign_id, status=status, channel=channel
    )
    pages = (total + per_page - 1) // per_page if per_page > 0 else 0
    return PaginatedResponse(
        items=items, total=total, page=page, per_page=per_page, pages=pages
    )


@router.get("/{message_id}", response_model=MessageResponse)
def get_message(
    message_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get message by ID"""
    service = OutreachService(db)
    return service.get_message(message_id)


@router.post("", response_model=MessageResponse, status_code=201)
def create_message(
    request: Request,
    message_data: MessageCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new message"""
    service = OutreachService(db)
    message = service.create_message(
        lead_id=message_data.lead_id, channel=message_data.channel,
        stage=message_data.stage, template_id=message_data.template_id,
        campaign_id=message_data.campaign_id,
        requires_approval=message_data.requires_approval
    )
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.MESSAGE_CREATE,
        resource=ResourceType.MESSAGE, resource_id=message.message_id,
        details={"channel": message.channel, "stage": message.stage, "lead_id": message.lead_id},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return message


@router.post("/{message_id}/approve", response_model=MessageResponse)
def approve_message(
    message_id: int,
    request: Request,
    approval: MessageApprovalRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Approve or reject a message"""
    service = OutreachService(db)
    message = service.approve_message(
        message_id=message_id, approved_by_id=current_user.id,
        approved=approval.approved, rejection_reason=approval.rejection_reason
    )
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id,
        action=AuditAction.MESSAGE_APPROVE if approval.approved else AuditAction.MESSAGE_REJECT,
        resource=ResourceType.MESSAGE, resource_id=message.message_id,
        details={"approved": approval.approved},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return message


@router.post("/{message_id}/send", response_model=MessageResponse)
def send_message(
    message_id: int,
    request: Request,
    provider_name: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Send an approved message"""
    service = OutreachService(db)
    message = service.send_message(message_id, provider_name)
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.MESSAGE_SEND,
        resource=ResourceType.MESSAGE, resource_id=message.message_id,
        details={"channel": message.channel, "status": message.status, "provider": message.provider_used},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return message
