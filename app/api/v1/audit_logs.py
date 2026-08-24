"""Audit Logs endpoints"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from app.database.session import get_db
from app.schemas.audit_log import AuditLogResponse
from app.schemas.common import PaginatedResponse
from app.services.audit_service import AuditService
from app.api.deps import get_current_superuser
from app.models.user import User

router = APIRouter(prefix="/audit-logs", tags=["Audit Logs"])


@router.get("/filters/actions")
def get_distinct_actions(
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db)
):
    """Get distinct action types"""
    service = AuditService(db)
    return service.get_distinct_actions()


@router.get("/filters/resources")
def get_distinct_resources(
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db)
):
    """Get distinct resource types"""
    service = AuditService(db)
    return service.get_distinct_resources()


@router.get("", response_model=PaginatedResponse[AuditLogResponse])
def list_audit_logs(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    user_id: Optional[int] = None,
    action: Optional[str] = None,
    resource: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db)
):
    """List audit logs with filters"""
    service = AuditService(db)
    logs, total = service.list_logs(
        page=page, per_page=per_page, user_id=user_id,
        action=action, resource=resource,
        start_date=start_date, end_date=end_date
    )
    pages = (total + per_page - 1) // per_page if per_page > 0 else 0
    return PaginatedResponse(
        items=logs, total=total, page=page, per_page=per_page, pages=pages
    )
