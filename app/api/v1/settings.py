"""Settings endpoints"""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from typing import Optional, List

from app.database.session import get_db
from app.schemas.setting import SettingResponse, SettingUpdate
from app.schemas.common import SuccessResponse
from app.services.setting_service import SettingService
from app.api.deps import (
    get_current_active_user, get_current_superuser,
    get_client_ip, get_user_agent
)
from app.models.user import User
from app.services.audit_service import AuditService
from app.core.constants import AuditAction, ResourceType

router = APIRouter(prefix="/settings", tags=["Settings"])


@router.get("", response_model=List[SettingResponse])
def list_settings(
    category: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List settings"""
    service = SettingService(db)
    include_private = current_user.is_superuser
    return service.list_settings(category=category, include_private=include_private)


@router.put("/{key}", response_model=SettingResponse)
def update_setting(
    key: str,
    request: Request,
    setting_data: SettingUpdate,
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db)
):
    """Update setting (superuser only)"""
    service = SettingService(db)
    setting = service.update_setting(key, setting_data.value)
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.SETTING_UPDATE,
        resource=ResourceType.SETTING, resource_id=key,
        details={"key": key, "value": str(setting_data.value)},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return setting


@router.post("/initialize", response_model=SuccessResponse)
def initialize_default_settings(
    request: Request,
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db)
):
    """Initialize default settings"""
    service = SettingService(db)
    service.initialize_default_settings()
    return SuccessResponse(message="Default settings initialized")
