"""Client Portal endpoints (public)"""

from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime

from app.database.session import get_db
from app.schemas.client import ClientPortalLogin, ClientPortalToken, ClientPortalInfo
from app.services.client_portal_service import ClientPortalService
from app.api.deps import get_client_ip, get_user_agent
from app.services.audit_service import AuditService
from app.core.constants import AuditAction, ResourceType

router = APIRouter(prefix="/client-portal", tags=["Client Portal"])


class MessageCreate(BaseModel):
    body: str
    subject: Optional[str] = None
    category: str = "general"
    priority: str = "normal"


class MessageResponse(BaseModel):
    id: int
    client_id: int
    direction: str
    subject: Optional[str] = None
    body: str
    category: str
    priority: str
    is_read: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


@router.post("/login", response_model=ClientPortalToken)
def portal_login(
    request: Request,
    login_data: ClientPortalLogin,
    db: Session = Depends(get_db)
):
    """Client portal login"""
    service = ClientPortalService(db)
    result = service.authenticate_client(
        client_token=login_data.client_token,
        password=login_data.password
    )
    return ClientPortalToken(
        portal_token=result["portal_token"],
        expires_in=result["expires_in"]
    )


@router.get("/info", response_model=ClientPortalInfo)
def get_portal_info(
    client_id: int,
    db: Session = Depends(get_db)
):
    """Get client portal information"""
    service = ClientPortalService(db)
    return service.get_portal_info(client_id)


@router.get("/messages", response_model=List[MessageResponse])
def get_messages(
    client_id: int,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get client messages"""
    service = ClientPortalService(db)
    return service.get_messages(client_id, page, per_page)


@router.post("/messages", response_model=MessageResponse)
def create_message(
    request: Request,
    client_id: int,
    message_data: MessageCreate,
    db: Session = Depends(get_db)
):
    """Create a new message from client"""
    service = ClientPortalService(db)
    message = service.create_message(
        client_id=client_id, body=message_data.body,
        subject=message_data.subject, category=message_data.category,
        priority=message_data.priority, direction="inbound"
    )
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=None, action=AuditAction.CLIENT_MESSAGE_CREATE,
        resource=ResourceType.CLIENT_MESSAGE, resource_id=str(message.id),
        details={"client_id": client_id, "direction": "inbound"},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return message


@router.post("/messages/{message_id}/read", response_model=MessageResponse)
def mark_message_read(
    message_id: int,
    db: Session = Depends(get_db)
):
    """Mark message as read"""
    service = ClientPortalService(db)
    return service.mark_message_read(message_id)
