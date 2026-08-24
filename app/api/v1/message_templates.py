"""Message Templates endpoints"""

from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from app.database.session import get_db
from app.schemas.message_template import MessageTemplateCreate, MessageTemplateUpdate, MessageTemplateResponse
from app.services.message_generator_service import MessageGeneratorService
from app.api.deps import get_current_active_user, get_current_superuser, get_client_ip, get_user_agent
from app.models.user import User
from app.services.audit_service import AuditService
from app.core.constants import AuditAction, ResourceType

router = APIRouter(prefix="/message-templates", tags=["Message Templates"])


@router.get("", response_model=List[MessageTemplateResponse])
def list_templates(
    channel: Optional[str] = None,
    stage: Optional[str] = None,
    is_active: Optional[bool] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List message templates"""
    service = MessageGeneratorService(db)
    return service.list_templates(channel, stage, is_active)


@router.post("", response_model=MessageTemplateResponse, status_code=201)
def create_template(
    request: Request,
    template_data: MessageTemplateCreate,
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db)
):
    """Create a new message template"""
    service = MessageGeneratorService(db)
    template = service.create_template(template_data.model_dump())
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.TEMPLATE_CREATE,
        resource=ResourceType.MESSAGE_TEMPLATE, resource_id=template.code,
        details={"name": template.name, "channel": template.channel},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return template
