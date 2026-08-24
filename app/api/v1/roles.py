"""Roles endpoints"""

from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database.session import get_db
from app.schemas.role import RoleCreate, RoleUpdate, RoleResponse
from app.schemas.common import PaginatedResponse, SuccessResponse
from app.services.role_service import RoleService
from app.api.deps import (
    get_current_active_user, get_current_superuser,
    get_client_ip, get_user_agent
)
from app.models.user import User
from app.services.audit_service import AuditService
from app.core.constants import AuditAction, ResourceType

router = APIRouter(prefix="/roles", tags=["Roles"])


@router.get("", response_model=PaginatedResponse[RoleResponse])
def list_roles(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    is_active: Optional[bool] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List all roles"""
    service = RoleService(db)
    roles, total = service.list_roles(page=page, per_page=per_page, is_active=is_active)
    pages = (total + per_page - 1) // per_page if per_page > 0 else 0
    return PaginatedResponse(
        items=roles, total=total, page=page, per_page=per_page, pages=pages
    )


@router.get("/permissions")
def get_available_permissions(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all available permissions"""
    service = RoleService(db)
    return service.get_available_permissions()


@router.get("/{role_id}", response_model=RoleResponse)
def get_role(
    role_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get role by ID"""
    service = RoleService(db)
    return service.get_role(role_id)


@router.post("", response_model=RoleResponse, status_code=201)
def create_role(
    request: Request,
    role_data: RoleCreate,
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db)
):
    """Create a new role"""
    service = RoleService(db)
    role = service.create_role(
        name=role_data.name, display_name=role_data.display_name,
        description=role_data.description, permissions=role_data.permissions
    )
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.ROLE_CREATE,
        resource=ResourceType.ROLE, resource_id=str(role.id),
        details={"name": role.name},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return role


@router.delete("/{role_id}", response_model=SuccessResponse)
def delete_role(
    role_id: int,
    request: Request,
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db)
):
    """Delete role"""
    service = RoleService(db)
    service.delete_role(role_id)
    
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id, action=AuditAction.ROLE_DELETE,
        resource=ResourceType.ROLE, resource_id=str(role_id),
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request)
    )
    
    return SuccessResponse(message="Role deleted successfully")
