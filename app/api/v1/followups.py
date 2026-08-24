"""Follow-ups endpoints"""

from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database.session import get_db
from app.schemas.followup import FollowupResponse, FollowupSkipRequest
from app.schemas.common import PaginatedResponse
from app.services.followup_service import FollowupService
from app.api.deps import get_current_active_user, get_current_superuser, get_client_ip, get_user_agent
from app.models.user import User
from app.services.audit_service import AuditService
from app.core.constants import AuditAction, ResourceType

router = APIRouter(prefix="/followups", tags=["Follow-ups"])


@router.get("", response_model=PaginatedResponse[FollowupResponse])
def list_followups(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    lead_id: Optional[int] = None,
    status: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List follow-ups"""
    service = FollowupService(db)
    items, total = service.list_followups(
        lead_id=lead_id, status=status, page=page, per_page=per_page
    )
    pages = (total + per_page - 1) // per_page if per_page > 0 else 0
    return PaginatedResponse(
        items=items, total=total, page=page, per_page=per_page, pages=pages
    )


@router.post("/process-due")
def process_due_followups(
    request: Request,
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db)
):
    """Process due follow-ups (admin only)"""
    service = FollowupService(db)
    messages = service.process_due_followups()
    return {"processed": len(messages), "message_ids": [m.message_id for m in messages]}


@router.post("/{followup_id}/skip", response_model=FollowupResponse)
def skip_followup(
    followup_id: int,
    request: Request,
    skip_data: FollowupSkipRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Skip a follow-up"""
    service = FollowupService(db)
    followup = service.skip_followup(followup_id, skip_data.reason)
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.FOLLOWUP_SKIP,
        resource=ResourceType.FOLLOWUP, resource_id=str(followup_id),
        details={"reason": skip_data.reason},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return followup
