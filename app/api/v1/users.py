"""Users endpoints"""

from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database.session import get_db
from app.schemas.user import UserCreate, UserUpdate, UserResponse, ResetPasswordRequest
from app.schemas.common import PaginatedResponse, SuccessResponse
from app.services.user_service import UserService
from app.api.deps import (
    get_current_active_user, get_current_superuser,
    get_client_ip, get_user_agent
)
from app.models.user import User
from app.services.audit_service import AuditService
from app.core.constants import AuditAction, ResourceType

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("", response_model=PaginatedResponse[UserResponse])
def list_users(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    is_active: Optional[bool] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List all users"""
    service = UserService(db)
    users, total = service.list_users(
        page=page, per_page=per_page, is_active=is_active, search=search
    )
    pages = (total + per_page - 1) // per_page if per_page > 0 else 0
    return PaginatedResponse(
        items=users, total=total, page=page, per_page=per_page, pages=pages
    )


@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get user by ID"""
    service = UserService(db)
    return service.get_user(user_id)


@router.post("", response_model=UserResponse, status_code=201)
def create_user(
    request: Request,
    user_data: UserCreate,
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db)
):
    """Create a new user (superuser only)"""
    service = UserService(db)
    user = service.create_user(
        email=user_data.email, password=user_data.password,
        full_name=user_data.full_name, role_ids=user_data.role_ids
    )
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.USER_CREATE,
        resource=ResourceType.USER, resource_id=str(user.id),
        details={"email": user.email},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return user


@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    request: Request,
    user_data: UserUpdate,
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db)
):
    """Update user (superuser only)"""
    service = UserService(db)
    update_dict = user_data.model_dump(exclude_unset=True)
    user = service.update_user(user_id, update_dict)
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.USER_UPDATE,
        resource=ResourceType.USER, resource_id=str(user.id),
        details=update_dict,
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return user


@router.delete("/{user_id}", response_model=SuccessResponse)
def delete_user(
    user_id: int,
    request: Request,
    soft: bool = Query(True),
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db)
):
    """Delete user (superuser only)"""
    service = UserService(db)
    service.delete_user(user_id, soft=soft)
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.USER_DELETE,
        resource=ResourceType.USER, resource_id=str(user_id),
        details={"soft_delete": soft},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return SuccessResponse(message="User deleted successfully")


@router.post("/{user_id}/reset-password", response_model=SuccessResponse)
def reset_password(
    user_id: int,
    request: Request,
    password_data: ResetPasswordRequest,
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db)
):
    """Reset user password"""
    service = UserService(db)
    service.reset_password(user_id, password_data.new_password)
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action="PASSWORD_RESET",
        resource=ResourceType.USER, resource_id=str(user_id),
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return SuccessResponse(message="Password reset successfully")
